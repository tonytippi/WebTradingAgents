from __future__ import annotations

from pathlib import Path

from app.core.config import DEFAULT_DB_PATH, settings
from app.core.db import init_db


def main() -> None:
    if settings.database_url.startswith("sqlite"):
        Path(DEFAULT_DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    init_db()
    print(f"Initialized database at {settings.database_url}")


if __name__ == "__main__":
    main()
