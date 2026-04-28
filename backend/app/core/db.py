from __future__ import annotations

from sqlalchemy import inspect, text
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DEFAULT_DB_PATH, settings


class Base(DeclarativeBase):
    pass


connect_args = (
    {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
)

engine = create_engine(settings.database_url, future=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    from app.models import (
        analysis_run,
        job,
        price_bar,
        run_section,
        signal,
        signal_outcome,
    )  # noqa: F401

    if settings.database_url.startswith("sqlite"):
        DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _ensure_jobs_columns()


def _ensure_jobs_columns() -> None:
    inspector = inspect(engine)
    if "jobs" not in inspector.get_table_names():
        return

    existing = {column["name"] for column in inspector.get_columns("jobs")}
    required_columns = {
        "claimed_by": "ALTER TABLE jobs ADD COLUMN claimed_by VARCHAR(128)",
        "claimed_at": "ALTER TABLE jobs ADD COLUMN claimed_at DATETIME",
        "heartbeat_at": "ALTER TABLE jobs ADD COLUMN heartbeat_at DATETIME",
        "recovery_count": "ALTER TABLE jobs ADD COLUMN recovery_count INTEGER DEFAULT 0 NOT NULL",
    }

    with engine.begin() as connection:
        for column_name, ddl in required_columns.items():
            if column_name not in existing:
                connection.execute(text(ddl))
