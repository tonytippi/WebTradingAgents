from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.analysis_run import AnalysisRun
from app.models.signal import Signal
from app.schemas.reports import (
    OutcomePreview,
    Pagination,
    ReportDetailResponse,
    ReportListItem,
    ReportListResponse,
    ReportSection,
    SignalPayload,
)


def list_reports(
    db: Session,
    ticker: str | None,
    signal: str | None,
    date_from: date | None,
    date_to: date | None,
    provider: str | None,
    page: int,
    page_size: int,
    sort: str,
) -> ReportListResponse:
    stmt = select(AnalysisRun).options(
        selectinload(AnalysisRun.signal), selectinload(AnalysisRun.outcomes)
    )

    if signal:
        stmt = stmt.join(AnalysisRun.signal).where(
            Signal.final_signal == signal.upper()
        )
    if ticker:
        stmt = stmt.where(AnalysisRun.ticker == ticker)
    if date_from:
        stmt = stmt.where(AnalysisRun.analysis_date >= date_from)
    if date_to:
        stmt = stmt.where(AnalysisRun.analysis_date <= date_to)
    if provider:
        stmt = stmt.where(AnalysisRun.llm_provider == provider)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.scalar(count_stmt) or 0

    if sort == "generated_at_asc":
        stmt = stmt.order_by(AnalysisRun.generated_at.asc())
    else:
        stmt = stmt.order_by(AnalysisRun.generated_at.desc())

    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    runs = db.scalars(stmt).all()

    items = [
        ReportListItem(
            id=run.id,
            ticker=run.ticker,
            analysis_date=run.analysis_date,
            generated_at=run.generated_at,
            final_signal=run.signal.final_signal if run.signal else None,
            llm_provider=run.llm_provider,
            deep_think_llm=run.deep_think_llm,
            quick_think_llm=run.quick_think_llm,
            outcomes=[
                OutcomePreview(
                    horizon_days=outcome.horizon_days,
                    return_pct=float(outcome.return_pct),
                    direction_correct=outcome.direction_correct,
                )
                for outcome in sorted(run.outcomes, key=lambda item: item.horizon_days)
            ],
        )
        for run in runs
    ]

    return ReportListResponse(
        items=items,
        pagination=Pagination(page=page, page_size=page_size, total=total),
    )


def get_report_detail(db: Session, run_id: int) -> ReportDetailResponse | None:
    stmt = (
        select(AnalysisRun)
        .options(
            selectinload(AnalysisRun.signal),
            selectinload(AnalysisRun.sections),
            selectinload(AnalysisRun.outcomes),
        )
        .where(AnalysisRun.id == run_id)
    )
    run = db.scalar(stmt)
    if run is None:
        return None

    return ReportDetailResponse(
        id=run.id,
        ticker=run.ticker,
        analysis_date=run.analysis_date,
        generated_at=run.generated_at,
        status=run.status,
        metadata={
            "llm_provider": run.llm_provider,
            "deep_think_llm": run.deep_think_llm,
            "quick_think_llm": run.quick_think_llm,
            "output_language": run.output_language,
        },
        raw_report_dir=run.raw_report_dir,
        complete_report_path=run.complete_report_path,
        signal=(
            SignalPayload(
                final_signal=run.signal.final_signal,
                rating_text_raw=run.signal.rating_text_raw,
                thesis_summary=run.signal.thesis_summary,
                entry_zone=run.signal.entry_zone,
                stop_zone=run.signal.stop_zone,
                target_zone=run.signal.target_zone,
            )
            if run.signal
            else None
        ),
        sections=[
            ReportSection(
                section_type=section.section_type,
                title=section.title,
                content_markdown=section.content_markdown,
                sort_order=section.sort_order,
                source_file=section.source_file,
            )
            for section in sorted(run.sections, key=lambda item: item.sort_order)
        ],
        outcomes=[
            OutcomePreview(
                horizon_days=outcome.horizon_days,
                return_pct=float(outcome.return_pct),
                direction_correct=outcome.direction_correct,
            )
            for outcome in sorted(run.outcomes, key=lambda item: item.horizon_days)
        ],
    )
