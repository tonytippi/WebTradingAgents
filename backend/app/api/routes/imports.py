from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.jobs import JobResponse
from app.schemas.runs import ImportReportsRequest
from app.services.ingestion.importer import enqueue_import_job


router = APIRouter(prefix="/imports", tags=["imports"])


@router.post("/reports", response_model=JobResponse)
def import_reports(
    payload: ImportReportsRequest, db: Session = Depends(get_db)
) -> JobResponse:
    return enqueue_import_job(db, payload)
