from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Signal(Base):
    __tablename__ = "signals"
    __table_args__ = (Index("ix_signals_final_signal", "final_signal"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    final_signal: Mapped[str] = mapped_column(String(16), nullable=False)
    rating_text_raw: Mapped[str] = mapped_column(String(64), nullable=False)
    thesis_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    entry_zone: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    stop_zone: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    target_zone: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    run = relationship("AnalysisRun", back_populates="signal")
