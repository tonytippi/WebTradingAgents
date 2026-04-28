from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import analytics, imports, jobs, reports, runs


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app() -> FastAPI:
    app = FastAPI(title="WebTradingAgents API", version="0.1.0")
    app.include_router(reports.router)
    app.include_router(imports.router)
    app.include_router(runs.router)
    app.include_router(jobs.router)
    app.include_router(analytics.router)

    if FRONTEND_DIR.exists():
        app.mount(
            "/assets", StaticFiles(directory=FRONTEND_DIR), name="frontend-assets"
        )

        @app.get("/", include_in_schema=False)
        def frontend_index() -> FileResponse:
            return FileResponse(FRONTEND_DIR / "index.html")

    return app


app = create_app()
