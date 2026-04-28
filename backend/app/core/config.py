from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]
DEFAULT_DB_PATH = BASE_DIR / "backend" / "data" / "webtradingagents.db"


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "WEBTRADINGAGENTS_DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}"
    )


settings = Settings()
