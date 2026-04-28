from __future__ import annotations

from pydantic import BaseModel


class AccuracyBucket(BaseModel):
    label: str
    total_signals: int
    directional_accuracy: float | None
    avg_return_pct: float | None


class AccuracySummary(BaseModel):
    total_signals: int
    directional_accuracy: float | None
    avg_return_pct: float | None


class AccuracySummaryResponse(BaseModel):
    summary: AccuracySummary
    by_ticker: list[AccuracyBucket]
