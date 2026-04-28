from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.jobs import JobResponse
from app.schemas.runs import CreateRunRequest
from app.services.tradingagents.graph_runner import enqueue_analysis_job


router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=JobResponse)
def create_run(payload: CreateRunRequest, db: Session = Depends(get_db)) -> JobResponse:
    return enqueue_analysis_job(db, payload)
