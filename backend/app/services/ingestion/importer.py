from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis_run import AnalysisRun
from app.models.job import Job
from app.models.run_section import RunSection
from app.models.signal import Signal
from app.schemas.jobs import JobResponse
from app.schemas.runs import ImportReportsRequest
from app.services.ingestion.heuristic_parser import enrich_signal_from_decision
from app.services.ingestion.scanner import ReportCandidate, scan_report_directories
from app.services.ingestion.stable_parser import parse_final_signal, parse_sections


@dataclass
class ImportResult:
    imported_runs: int
    skipped_runs: int


def enqueue_import_job(db: Session, payload: ImportReportsRequest) -> JobResponse:
    job = Job(
        job_type="import_reports",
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


def process_import_job(db: Session, job: Job) -> Job:
    payload = ImportReportsRequest.model_validate_json(job.payload_json or "{}")
    job.status = "running"
    job.error_message = None
    job.heartbeat_at = datetime.utcnow()
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        result = import_reports(db, payload.reports_root)
        job.status = "succeeded"
        job.completed_at = datetime.utcnow()
        job.heartbeat_at = job.completed_at
        job.log_excerpt = (
            f"Imported {result.imported_runs} runs, skipped {result.skipped_runs}."
        )
    except Exception as exc:  # pragma: no cover - defensive path
        job.status = "failed"
        job.completed_at = datetime.utcnow()
        job.heartbeat_at = job.completed_at
        job.error_message = str(exc)
        job.log_excerpt = str(exc)

    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def import_reports(db: Session, reports_root: str | Path) -> ImportResult:
    imported_runs = 0
    skipped_runs = 0
    for candidate in scan_report_directories(reports_root):
        if _run_exists(db, candidate):
            skipped_runs += 1
            continue
        _import_candidate(db, candidate)
        imported_runs += 1
    db.commit()
    return ImportResult(imported_runs=imported_runs, skipped_runs=skipped_runs)


def _run_exists(db: Session, candidate: ReportCandidate) -> bool:
    stmt = select(AnalysisRun.id).where(
        AnalysisRun.raw_report_dir == str(candidate.report_dir)
    )
    return db.scalar(stmt) is not None


def _import_candidate(db: Session, candidate: ReportCandidate) -> AnalysisRun:
    run = AnalysisRun(
        ticker=candidate.ticker,
        analysis_date=candidate.generated_at.date(),
        generated_at=candidate.generated_at,
        status="imported",
        source_type="imported",
        raw_report_dir=str(candidate.report_dir),
        complete_report_path=str(candidate.complete_report_path)
        if candidate.complete_report_path
        else None,
    )
    db.add(run)
    db.flush()

    for section in parse_sections(candidate.report_dir):
        db.add(
            RunSection(
                run_id=run.id,
                section_type=section.section_type,
                title=section.title,
                source_file=section.source_file,
                content_markdown=section.content_markdown,
                sort_order=section.sort_order,
            )
        )

    parsed_signal = parse_final_signal(candidate.decision_path)
    if parsed_signal and candidate.decision_path and candidate.decision_path.exists():
        enriched_signal = enrich_signal_from_decision(
            candidate.decision_path.read_text(encoding="utf-8"), parsed_signal
        )
        if enriched_signal is None:
            return run
        db.add(
            Signal(
                run_id=run.id,
                final_signal=enriched_signal.final_signal,
                rating_text_raw=enriched_signal.rating_text_raw,
                thesis_summary=enriched_signal.thesis_summary,
                entry_zone=enriched_signal.entry_zone,
                stop_zone=enriched_signal.stop_zone,
                target_zone=enriched_signal.target_zone,
            )
        )
    return run
