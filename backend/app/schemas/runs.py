from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class ImportReportsRequest(BaseModel):
    reports_root: str = Field(..., min_length=1)


class CreateRunRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=32)
    analysis_date: date
    llm_provider: str = Field(..., min_length=1)
    deep_think_llm: str = Field(..., min_length=1)
    quick_think_llm: str = Field(..., min_length=1)
    analysts: list[str] = Field(default_factory=list)
    output_language: str = Field(default="English")
