from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.analysis_run import AnalysisRun
from app.models.price_bar import PriceBar
from app.models.signal import Signal
from app.models.signal_outcome import SignalOutcome
from app.services.market_data.provider import ensure_price_bars


def recalculate_outcomes_for_run(
    db: Session, run: AnalysisRun, horizons: list[int] | None = None
) -> None:
    if run.signal is None or run.analysis_date is None:
        return
    horizons = horizons or [1, 5, 20]
    bars = ensure_price_bars(
        db,
        run.ticker,
        run.analysis_date - timedelta(days=5),
        run.analysis_date + timedelta(days=max(horizons) + 10),
    )
    if not bars:
        return

    by_date = {bar.trading_date: bar for bar in bars}
    signal_bar = by_date.get(run.analysis_date)
    if signal_bar is None:
        return

    sorted_dates = sorted(by_date)
    signal_index = sorted_dates.index(run.analysis_date)
    for horizon in horizons:
        target_index = signal_index + horizon
        if target_index >= len(sorted_dates):
            continue
        target_bar = by_date[sorted_dates[target_index]]
        return_pct = (
            (Decimal(target_bar.close) - Decimal(signal_bar.close))
            / Decimal(signal_bar.close)
        ) * Decimal(100)
        direction_correct = _is_direction_correct(
            run.signal.final_signal, float(return_pct)
        )

        existing = (
            db.query(SignalOutcome)
            .filter(
                SignalOutcome.run_id == run.id, SignalOutcome.horizon_days == horizon
            )
            .one_or_none()
        )
        if existing is None:
            existing = SignalOutcome(
                run_id=run.id,
                horizon_days=horizon,
                close_at_signal=float(signal_bar.close),
                close_at_horizon=float(target_bar.close),
                return_pct=float(return_pct),
                direction_correct=direction_correct,
            )
        else:
            existing.close_at_signal = float(signal_bar.close)
            existing.close_at_horizon = float(target_bar.close)
            existing.return_pct = float(return_pct)
            existing.direction_correct = direction_correct
        db.add(existing)
    db.commit()


def _is_direction_correct(signal: str, return_pct: float) -> bool:
    if signal == "BUY":
        return return_pct > 0
    if signal == "SELL":
        return return_pct < 0
    if signal == "HOLD":
        return -2 <= return_pct <= 2
    return False
