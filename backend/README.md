# Backend Foundation

This folder contains the current backend foundation for WebTradingAgents.

## Included in current MVP backend foundation

- SQLAlchemy models for:
  - `analysis_runs`
  - `run_sections`
  - `signals`
  - `price_bars`
  - `signal_outcomes`
  - `jobs`
- shared DB engine/session setup
- local SQLite initialization script
- FastAPI app and route skeletons for reports, imports, runs, jobs, and analytics
- report scanning/import pipeline for `TradingAgents/reports/`
- live `TradingAgentsGraph` job execution with DB-backed queue worker
- built-in frontend shell served from FastAPI in `../frontend/`

## Local setup

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uv pip install -e .
uv run python -m app.scripts.init_db
```

By default the SQLite database is created at `backend/data/webtradingagents.db`.

This project assumes `uv` is available on the machine.

## Run the API

```bash
uv run uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/` to access both the API and the built-in frontend shell from the same server.

## Run the job worker

In a second terminal:

```bash
cd backend
source .venv/bin/activate
uv run python -m app.workers.process_jobs
```

The API now creates `queued` jobs for imports and analysis runs. The worker is responsible for picking them up and moving them through `running` to `succeeded` or `failed`.

The Jobs UI supports:

- status badges
- filtering and search
- job detail/log inspection
- manual retry for failed jobs
- linked report navigation when a run produced a report

## Useful next commands

```bash
uv run python -m app.scripts.init_db
uv run python -m app.scripts.recalculate_outcomes
uv run python -m app.scripts.smoke_test
```

## Smoke test

With the API server running, you can execute a lightweight smoke test for the core flows:

```bash
uv run python -m app.scripts.smoke_test
```

The script checks:

- `GET /reports`
- `GET /jobs`
- `GET /analytics/accuracy?horizon_days=5`
- `POST /imports/reports`

It is intended as a fast regression check for local changes, not a replacement for a full test suite.

## Real TradingAgents integration

- New analysis runs now execute through `TradingAgentsGraph` inside `backend/app/workers/run_analysis.py`.
- The worker writes report artifacts into the `TradingAgents/reports` structure that the importer understands.
- Required provider credentials still need to be present in the environment before you trigger `POST /runs`.
- Market data now attempts to fetch daily candles from Yahoo Finance and cache them into `price_bars`; placeholder bars are only used as a fallback when live fetch fails.
