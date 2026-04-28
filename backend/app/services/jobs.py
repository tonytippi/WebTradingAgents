from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import asc, desc, or_, update
from sqlalchemy.orm import Session

from app.models.job import Job
from app.schemas.jobs import JobResponse


STALE_JOB_TIMEOUT = timedelta(minutes=10)
MAX_JOB_RECOVERIES = 3


def get_job_response(db: Session, job_id: int) -> JobResponse | None:
    job = db.get(Job, job_id)
    if job is None:
        return None

    return _to_job_response(job)


def list_job_responses(db: Session, limit: int = 50) -> list[JobResponse]:
    jobs = db.query(Job).order_by(desc(Job.created_at), desc(Job.id)).limit(limit).all()
    return [_to_job_response(job) for job in jobs]


def claim_next_queued_job(db: Session, worker_id: str) -> Job | None:
    recover_stale_running_jobs(db)

    candidate = (
        db.query(Job.id)
        .filter(Job.status == "queued")
        .order_by(asc(Job.created_at), asc(Job.id))
        .first()
    )
    if candidate is None:
        return None

    now = datetime.utcnow()
    claimed = db.execute(
        update(Job)
        .where(Job.id == candidate.id)
        .where(Job.status == "queued")
        .values(
            status="running",
            claimed_by=worker_id,
            claimed_at=now,
            heartbeat_at=now,
            started_at=now,
            log_excerpt=f"Claimed by {worker_id} at {now.isoformat()}Z",
            error_message=None,
        )
    )
    db.commit()
    if claimed.rowcount != 1:
        return None
    return db.get(Job, candidate.id)


def touch_job_heartbeat(db: Session, job: Job) -> Job:
    job.heartbeat_at = datetime.utcnow()
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def recover_stale_running_jobs(db: Session) -> int:
    now = datetime.utcnow()
    stale_before = now - STALE_JOB_TIMEOUT
    stale_jobs = (
        db.query(Job)
        .filter(Job.status == "running")
        .filter(or_(Job.heartbeat_at.is_(None), Job.heartbeat_at < stale_before))
        .all()
    )

    recovered = 0
    for job in stale_jobs:
        if job.recovery_count >= MAX_JOB_RECOVERIES:
            job.status = "failed"
            job.completed_at = now
            job.heartbeat_at = now
            job.error_message = "Job exceeded stale recovery limit"
            job.log_excerpt = (
                f"Marked failed after {job.recovery_count} stale recovery attempts."
            )
        else:
            job.status = "queued"
            job.claimed_by = None
            job.claimed_at = None
            job.heartbeat_at = now
            job.recovery_count += 1
            job.log_excerpt = f"Recovered stale job at {now.isoformat()}Z; requeued attempt {job.recovery_count}."
        db.add(job)
        recovered += 1

    if recovered:
        db.commit()
    return recovered


def retry_failed_job(db: Session, job_id: int) -> JobResponse | None:
    job = db.get(Job, job_id)
    if job is None:
        return None
    if job.status != "failed":
        return _to_job_response(job)

    now = datetime.utcnow()
    job.status = "queued"
    job.claimed_by = None
    job.claimed_at = None
    job.heartbeat_at = now
    job.started_at = None
    job.completed_at = None
    job.error_message = None
    job.log_excerpt = f"Manually retried at {now.isoformat()}Z"
    db.add(job)
    db.commit()
    db.refresh(job)
    return _to_job_response(job)


def _to_job_response(job: Job) -> JobResponse:
    return JobResponse(
        id=job.id,
        job_type=job.job_type,
        status=job.status,
        run_id=job.run_id,
        payload_json=job.payload_json,
        claimed_by=job.claimed_by,
        claimed_at=job.claimed_at,
        heartbeat_at=job.heartbeat_at,
        recovery_count=job.recovery_count,
        started_at=job.started_at,
        completed_at=job.completed_at,
        error_message=job.error_message,
        log_excerpt=job.log_excerpt,
    )
