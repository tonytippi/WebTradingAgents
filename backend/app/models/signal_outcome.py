from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class SignalOutcome(Base):
    __tablename__ = "signal_outcomes"
    __table_args__ = (
        UniqueConstraint(
            "run_id", "horizon_days", name="uq_signal_outcomes_run_horizon"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False
    )
    horizon_days: Mapped[int] = mapped_column(Integer, nullable=False)
    close_at_signal: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    close_at_horizon: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    return_pct: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    direction_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    max_drawdown_pct: Mapped[Optional[float]] = mapped_column(
        Numeric(10, 4), nullable=True
    )
    benchmark_return_pct: Mapped[Optional[float]] = mapped_column(
        Numeric(10, 4), nullable=True
    )
    alpha_return_pct: Mapped[Optional[float]] = mapped_column(
        Numeric(10, 4), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    run = relationship("AnalysisRun", back_populates="outcomes")
