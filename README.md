# WebTradingAgents

WebTradingAgents is a web-based research and validation cockpit built on top of `TradingAgents`.

It turns raw Markdown reports into a browsable system for:

- historical report exploration
- new analysis run orchestration
- job tracking and recovery
- signal visualization on price charts
- accuracy evaluation across horizons, providers, and models
- side-by-side comparison of report outcomes

## What It Does

The application is designed for internal research and evaluation workflows where you want to answer questions like:

- What did the agent recommend on a given day?
- Why did it recommend `BUY`, `SELL`, or `HOLD`?
- Where does that signal sit on the price chart?
- Was the signal directionally correct after 1, 5, or 20 trading days?
- Which provider/model configuration appears more reliable over time?

## Main Capabilities

- Import historical reports from `TradingAgents/reports/`
- Normalize final decisions into `BUY`, `SELL`, `HOLD`
- Browse reports by ticker, signal, date range, provider, and model
- Open structured report detail views with chart, sections, and thesis summary
- Queue new analysis runs from the web UI
- Track jobs with:
  - status badges
  - search and filters
  - detail/log inspection
  - stale recovery
  - manual retry for failed jobs
- Compare up to two reports on a shared candlestick chart
- Evaluate accuracy by ticker/provider/model/date range/horizon
- Share deep-linked report and compare states
- Export report and compare snapshots as HTML

## Project Layout

- `backend/` - FastAPI app, queue worker, DB models, ingestion, analytics, scripts
- `frontend/` - static frontend shell served directly by FastAPI
- `_bmad-output/` - planning and implementation artifacts generated during design and build

## Prerequisites

- `uv`
- Python 3.11+
- local access to the `TradingAgents` repository
- provider credentials required by `TradingAgents` when creating new runs

Expected local path for TradingAgents by default:

- `/home/sonnh/projects/tools/TradingAgents`

You can override this with environment variables if needed.

## Setup

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uv pip install -e .
uv run python -m app.scripts.init_db
```

The default SQLite database is created at `backend/data/webtradingagents.db`.

## Run The App

Terminal 1 - API and frontend:

```bash
cd backend
source .venv/bin/activate
uv run uvicorn app.main:app --reload
```

Terminal 2 - queue worker:

```bash
cd backend
source .venv/bin/activate
uv run python -m app.workers.process_jobs
```

Open:

- `http://127.0.0.1:8000/` - app UI
- `http://127.0.0.1:8000/docs` - API docs

## End-to-End Workflow

### 1. Import Historical Reports

Use the `Quick Import` panel in the UI.

Default source path:

- `/home/sonnh/projects/tools/TradingAgents/reports`

This creates a queued job, which the worker processes in the background.

### 2. Explore Reports

Use the Reports explorer to filter by:

- ticker
- signal
- date range
- provider
- model

Then click a report to open:

- structured report sections
- candlestick chart
- signal markers
- hover OHLC/crosshair interactions

### 3. Generate New Reports

Use the Run Center to submit:

- ticker
- analysis date
- provider
- deep model
- quick model
- selected analysts
- output language

The run is queued, executed by the worker, then re-imported into the explorer automatically.

### 4. Inspect Jobs

The Jobs panel supports:

- status filtering
- text search
- job detail inspection
- linked report navigation
- manual retry for failed jobs

Queue safety features include:

- DB-backed queued jobs
- worker claim metadata
- live heartbeat for analysis runs
- stale-job recovery with retry limits

### 5. Evaluate Accuracy

Use Accuracy Lab to filter by:

- horizon
- ticker
- provider
- model
- date range

The app attempts to fetch real daily price bars from Yahoo Finance and caches them in `price_bars`. If live fetch fails, it falls back to placeholder bars so the UI remains usable.

### 6. Compare Reports

Select up to two reports to compare:

- thesis summary
- realized outcomes
- shared candlestick chart with indexed markers

You can also:

- copy a deep link for the compare state
- export an HTML snapshot

## Smoke Test

With the API server running, execute:

```bash
cd backend
source .venv/bin/activate
uv run python -m app.scripts.smoke_test
```

The smoke test checks:

- `GET /reports`
- `GET /jobs`
- `GET /analytics/accuracy?horizon_days=5`
- `POST /imports/reports`

It is meant as a lightweight regression check for local development.

## Useful Commands

```bash
cd backend
source .venv/bin/activate
uv run python -m app.scripts.init_db
uv run python -m app.scripts.recalculate_outcomes
uv run python -m app.scripts.smoke_test
```

## Notes

- New analysis runs use `TradingAgentsGraph` via `backend/app/workers/run_analysis.py`
- Report artifacts are written into the `TradingAgents/reports` structure the importer already understands
- Queue processing is asynchronous once the worker is running
- Export/share features are client-side and intended for internal workflows

## Current State

This repository is in a strong internal MVP state:

- feature-complete enough for report research and validation workflows
- observable enough for debugging queue and ingestion behavior
- structured enough to evolve toward production hardening later

Natural next steps beyond MVP would be:

- richer automated tests beyond smoke coverage
- stronger auth/access control
- deeper analytics and benchmark reporting
- more advanced chart tooling if needed
