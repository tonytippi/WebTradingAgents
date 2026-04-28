from __future__ import annotations

from app.core.db import SessionLocal
from app.models.analysis_run import AnalysisRun
from app.services.analytics.outcomes import recalculate_outcomes_for_run


def main() -> None:
    session = SessionLocal()
    try:
        runs = session.query(AnalysisRun).all()
        for run in runs:
            recalculate_outcomes_for_run(session, run)
        print(f"Recalculated outcomes for {len(runs)} runs")
    finally:
        session.close()


if __name__ == "__main__":
    main()
