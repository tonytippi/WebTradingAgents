from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    __table_args__ = (
        Index("ix_analysis_runs_ticker_generated_at", "ticker", "generated_at"),
        Index("ix_analysis_runs_status", "status"),
        Index("ix_analysis_runs_source_type", "source_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(32), nullable=False)
    analysis_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="imported")
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)
    llm_provider: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    deep_think_llm: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    quick_think_llm: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    output_language: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    config_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    raw_report_dir: Mapped[str] = mapped_column(Text, nullable=False)
    complete_report_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    sections = relationship(
        "RunSection", back_populates="run", cascade="all, delete-orphan"
    )
    signal = relationship(
        "Signal", back_populates="run", uselist=False, cascade="all, delete-orphan"
    )
    outcomes = relationship(
        "SignalOutcome", back_populates="run", cascade="all, delete-orphan"
    )
    jobs = relationship("Job", back_populates="run")
