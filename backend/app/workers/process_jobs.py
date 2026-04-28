from __future__ import annotations

import os
import time

from app.core.db import SessionLocal, init_db
from app.models.job import Job
from app.services.ingestion.importer import process_import_job
from app.services.jobs import (
    claim_next_queued_job,
    recover_stale_running_jobs,
    touch_job_heartbeat,
)
from app.services.tradingagents.graph_runner import process_analysis_job


WORKER_ID = os.getenv("WEBTRADINGAGENTS_WORKER_ID") or f"pid-{os.getpid()}"


def process_next_job() -> bool:
    session = SessionLocal()
    try:
        recover_stale_running_jobs(session)
        job = claim_next_queued_job(session, WORKER_ID)
        if job is None:
            return False
        if job.job_type == "import_reports":
            touch_job_heartbeat(session, job)
            process_import_job(session, job)
        elif job.job_type == "run_analysis":
            touch_job_heartbeat(session, job)
            process_analysis_job(session, job)
        else:
            job.status = "failed"
            job.completed_at = job.heartbeat_at
            job.error_message = f"Unsupported job type: {job.job_type}"
            session.add(job)
            session.commit()
        return True
    finally:
        session.close()


def main() -> None:
    init_db()
    print(f"WebTradingAgents job worker started: {WORKER_ID}")
    while True:
        handled = process_next_job()
        if not handled:
            time.sleep(2)


if __name__ == "__main__":
    main()
