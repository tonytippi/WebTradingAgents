from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel


class OutcomePreview(BaseModel):
    horizon_days: int
    return_pct: float | None = None
    direction_correct: bool | None = None


class ReportListItem(BaseModel):
    id: int
    ticker: str
    analysis_date: date | None = None
    generated_at: datetime
    final_signal: str | None = None
    llm_provider: str | None = None
    deep_think_llm: str | None = None
    quick_think_llm: str | None = None
    outcomes: list[OutcomePreview] = []


class Pagination(BaseModel):
    page: int
    page_size: int
    total: int


class ReportListResponse(BaseModel):
    items: list[ReportListItem]
    pagination: Pagination


class ReportSection(BaseModel):
    section_type: str
    title: str
    content_markdown: str
    sort_order: int
    source_file: str


class SignalPayload(BaseModel):
    final_signal: str | None = None
    rating_text_raw: str | None = None
    thesis_summary: str | None = None
    entry_zone: str | None = None
    stop_zone: str | None = None
    target_zone: str | None = None


class ReportDetailResponse(BaseModel):
    id: int
    ticker: str
    analysis_date: date | None = None
    generated_at: datetime
    status: str
    metadata: dict[str, str | None]
    raw_report_dir: str
    complete_report_path: str | None = None
    signal: SignalPayload | None = None
    sections: list[ReportSection]
    outcomes: list[OutcomePreview]


class ChartBar(BaseModel):
    time: str
    open: float
    high: float
    low: float
    close: float


class ChartMarker(BaseModel):
    time: str
    position: str
    color: str
    shape: str
    text: str


class ReportChartResponse(BaseModel):
    ticker: str
    bars: list[ChartBar]
    markers: list[ChartMarker]
