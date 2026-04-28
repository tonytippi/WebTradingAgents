from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.analytics import AccuracySummaryResponse
from app.services.analytics.aggregations import get_accuracy_summary


router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/accuracy", response_model=AccuracySummaryResponse)
def accuracy(
    horizon_days: int = Query(..., ge=1),
    ticker: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    db: Session = Depends(get_db),
) -> AccuracySummaryResponse:
    return get_accuracy_summary(
        db=db,
        horizon_days=horizon_days,
        ticker=ticker,
        provider=provider,
        model=model,
        date_from=date_from,
        date_to=date_to,
    )
