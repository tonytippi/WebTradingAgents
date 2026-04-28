from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.analysis_run import AnalysisRun
from app.models.price_bar import PriceBar
from app.models.signal import Signal
from app.models.signal_outcome import SignalOutcome
from app.schemas.analytics import (
    AccuracyBucket,
    AccuracySummary,
    AccuracySummaryResponse,
)
from app.schemas.reports import ChartBar, ChartMarker, ReportChartResponse
from app.services.market_data.provider import ensure_price_bars


def get_accuracy_summary(
    db: Session,
    horizon_days: int,
    ticker: str | None,
    provider: str | None,
    model: str | None,
    date_from: date | None,
    date_to: date | None,
) -> AccuracySummaryResponse:
    query = (
        db.query(
            AnalysisRun.ticker,
            SignalOutcome.direction_correct,
            SignalOutcome.return_pct,
        )
        .join(SignalOutcome, SignalOutcome.run_id == AnalysisRun.id)
        .filter(SignalOutcome.horizon_days == horizon_days)
    )
    if ticker:
        query = query.filter(AnalysisRun.ticker == ticker)
    if provider:
        query = query.filter(AnalysisRun.llm_provider == provider)
    if model:
        like_pattern = f"%{model}%"
        query = query.filter(
            (AnalysisRun.deep_think_llm.ilike(like_pattern))
            | (AnalysisRun.quick_think_llm.ilike(like_pattern))
        )
    if date_from:
        query = query.filter(AnalysisRun.analysis_date >= date_from)
    if date_to:
        query = query.filter(AnalysisRun.analysis_date <= date_to)

    rows = query.all()
    summary = _aggregate_rows(rows)

    by_ticker: list[AccuracyBucket] = []
    ticker_groups: dict[str, list[tuple[str, bool, float]]] = {}
    for row in rows:
        ticker_groups.setdefault(row.ticker, []).append(row)
    for bucket_ticker, bucket_rows in sorted(ticker_groups.items()):
        agg = _aggregate_rows(bucket_rows)
        by_ticker.append(
            AccuracyBucket(
                label=bucket_ticker,
                total_signals=agg.total_signals,
                directional_accuracy=agg.directional_accuracy,
                avg_return_pct=agg.avg_return_pct,
            )
        )

    return AccuracySummaryResponse(summary=summary, by_ticker=by_ticker)


def _aggregate_rows(rows: list) -> AccuracySummary:
    total = len(rows)
    if total == 0:
        return AccuracySummary(
            total_signals=0, directional_accuracy=None, avg_return_pct=None
        )
    correct = sum(1 for row in rows if row.direction_correct)
    avg_return = sum(float(row.return_pct) for row in rows) / total
    return AccuracySummary(
        total_signals=total,
        directional_accuracy=correct / total,
        avg_return_pct=avg_return,
    )


def build_report_chart_data(db: Session, run_id: int) -> ReportChartResponse | None:
    run = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
    if run is None:
        return None
    center_date = run.analysis_date or run.generated_at.date()
    bars = ensure_price_bars(
        db,
        run.ticker,
        center_date - timedelta(days=30),
        center_date + timedelta(days=30),
    )
    markers: list[ChartMarker] = []
    if run.signal:
        signal = run.signal.final_signal
        color = {"BUY": "#2E8B57", "SELL": "#B22222", "HOLD": "#A67C52"}.get(
            signal, "#666666"
        )
        shape = {"BUY": "arrowUp", "SELL": "arrowDown", "HOLD": "circle"}.get(
            signal, "circle"
        )
        markers.append(
            ChartMarker(
                time=center_date.isoformat(),
                position="aboveBar" if signal != "SELL" else "belowBar",
                color=color,
                shape=shape,
                text=signal,
            )
        )
    return ReportChartResponse(
        ticker=run.ticker,
        bars=[
            ChartBar(
                time=bar.trading_date.isoformat(),
                open=float(bar.open),
                high=float(bar.high),
                low=float(bar.low),
                close=float(bar.close),
            )
            for bar in bars
        ],
        markers=markers,
    )
