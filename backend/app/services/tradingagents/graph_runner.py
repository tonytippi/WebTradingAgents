from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import os
import subprocess
import sys
import time

from sqlalchemy.orm import Session

from app.models.analysis_run import AnalysisRun
from app.models.job import Job
from app.schemas.jobs import JobResponse
from app.schemas.runs import CreateRunRequest
from app.services.ingestion.importer import import_reports
from app.services.jobs import touch_job_heartbeat


def enqueue_analysis_job(db: Session, payload: CreateRunRequest) -> JobResponse:
    job = Job(
        job_type="run_analysis",
        status="queued",
        payload_json=payload.model_dump_json(),
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    return JobResponse(
        id=job.id,
        job_type=job.job_type,
        status=job.status,
        run_id=job.run_id,
        started_at=job.started_at,
        completed_at=job.completed_at,
        error_message=job.error_message,
        log_excerpt=job.log_excerpt,
    )


def process_analysis_job(db: Session, job: Job) -> Job:
    payload = CreateRunRequest.model_validate_json(job.payload_json or "{}")
    job.status = "running"
    job.error_message = None
    job.heartbeat_at = datetime.utcnow()
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        report_dir = run_analysis(db, job, payload)
        job.log_excerpt = f"Generated report at {report_dir}"
        imported = import_reports(db, str(Path(report_dir).parent))
        latest_run = (
            db.query(AnalysisRun)
            .filter(AnalysisRun.raw_report_dir == report_dir)
            .order_by(AnalysisRun.id.desc())
            .first()
        )
        job.run_id = latest_run.id if latest_run else None
        job.status = "succeeded"
        job.completed_at = datetime.utcnow()
        job.heartbeat_at = job.completed_at
        if imported.imported_runs == 0:
            job.log_excerpt = (
                f"Generated report at {report_dir}, but no new import detected."
            )
    except Exception as exc:  # pragma: no cover
        job.status = "failed"
        job.completed_at = datetime.utcnow()
        job.heartbeat_at = job.completed_at
        job.error_message = str(exc)
        job.log_excerpt = str(exc)

    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def run_analysis(db: Session, job: Job, payload: CreateRunRequest) -> str:
    trading_agents_root = os.getenv(
        "TRADING_AGENTS_ROOT", "/home/sonnh/projects/tools/TradingAgents"
    )
    script = Path(__file__).resolve().parents[2] / "workers" / "run_analysis.py"
    env = os.environ.copy()
    env["TRADING_AGENTS_ROOT"] = trading_agents_root
    env["TRADING_AGENTS_REPORTS_DIR"] = str(Path(trading_agents_root) / "reports")
    env["WEBTRADINGAGENTS_RUN_PAYLOAD"] = payload.model_dump_json()
    command = [sys.executable, str(script)]
    process = subprocess.Popen(
        command,
        env=env,
        capture_output=True,
        text=True,
    )
    while True:
        return_code = process.poll()
        if return_code is not None:
            break
        job.log_excerpt = f"Worker heartbeat at {datetime.utcnow().isoformat()}Z"
        db.add(job)
        db.commit()
        db.refresh(job)
        touch_job_heartbeat(db, job)
        time.sleep(5)

    stdout, stderr = process.communicate()
    if process.returncode != 0:
        raise RuntimeError(
            stderr.strip() or stdout.strip() or "TradingAgents worker failed"
        )

    result = json.loads(stdout.strip())
    return result["report_dir"]
