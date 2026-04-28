from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.reports import (
    ReportChartResponse,
    ReportDetailResponse,
    ReportListResponse,
)
from app.services.analytics.aggregations import build_report_chart_data
from app.services.report_queries import get_report_detail, list_reports


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=ReportListResponse)
def get_reports(
    ticker: str | None = None,
    signal: str | None = None,
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    provider: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort: str = "generated_at_desc",
    db: Session = Depends(get_db),
) -> ReportListResponse:
    return list_reports(
        db=db,
        ticker=ticker,
        signal=signal,
        date_from=date_from,
        date_to=date_to,
        provider=provider,
        page=page,
        page_size=page_size,
        sort=sort,
    )


@router.get("/{run_id}", response_model=ReportDetailResponse)
def get_report(run_id: int, db: Session = Depends(get_db)) -> ReportDetailResponse:
    result = get_report_detail(db, run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return result


@router.get("/{run_id}/chart", response_model=ReportChartResponse)
def get_report_chart(run_id: int, db: Session = Depends(get_db)) -> ReportChartResponse:
    result = build_report_chart_data(db, run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Report chart data not found")
    return result
