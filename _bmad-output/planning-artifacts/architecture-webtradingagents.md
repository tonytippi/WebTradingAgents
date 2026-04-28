# Architecture: WebTradingAgents

## Overview

WebTradingAgents duoc thiet ke nhu mot lop web orchestration va analytics nam tren `TradingAgents`. Muc tieu la giu nguyen engine phan tich hien co, dong thoi bo sung cac capability ma CLI chua cung cap tot: luu tru report co cau truc, tra cuu lich su, run management, chart overlay, va accuracy analytics.

## Architectural Goals

- Tai su dung truc tiep `TradingAgentsGraph` thay vi phu thuoc vao CLI UI.
- Tach biet raw artifacts va normalized data de audit/debug de dang.
- Ho tro ingest report lich su va tao run moi trong cung mot he thong.
- Toi uu cho kha nang mo rong them parser, metrics, va compare modes.
- Don gian de prototype, nhung khong khoa chat huong mo rong.

## Proposed Stack

### Backend

- Python `FastAPI`
- Import truc tiep `TradingAgentsGraph` tu repo `TradingAgents`
- Pydantic cho request/response schema

### Job Execution

- Giai doan dau: background worker don gian hoac `RQ`
- Muc tieu: queue job, cap nhat status, luu logs, retry co kiem soat

### Database

- Prototype: SQLite
- Khuyen nghi san xuat/scale nho: PostgreSQL

### Frontend

- React hoac Next.js
- Charting: TradingView Lightweight Charts hoac Apache ECharts
- UI component layer tuy chon theo stack hien co

### Storage

- Luu `raw_report_dir` va cac file markdown goc
- Co the luu tren filesystem local trong MVP

## High-Level Components

### 1. Report Ingestion Service

Chuc nang:

- scan thu muc `TradingAgents/reports/`
- phat hien run moi hoac run lich su
- parse metadata tu ten thu muc va file markdown
- normalize signal va section content
- luu vao database

### 2. Analysis Orchestrator

Chuc nang:

- nhan request tao run moi tu web
- build config dua tren user input
- goi `TradingAgentsGraph.propagate(ticker, date)`
- thu gom artifacts va logs sau khi chay
- kick ingestion de dong bo du lieu

### 3. Report Query API

Chuc nang:

- tra danh sach report co paging/filter/sort
- tra chi tiet report va section content
- tra signal data de render chart va compare

### 4. Market Data Service

Chuc nang:

- lay OHLCV cho ticker theo khoang thoi gian
- cache gia de tinh accuracy nhanh hon
- chuan hoa timezone va ngay giao dich

### 5. Accuracy Engine

Chuc nang:

- tinh directional accuracy theo horizon
- tinh return, drawdown, benchmark, alpha neu can
- luu ket qua de truy van nhanh

## Data Model

### `analysis_runs`

- `id`
- `ticker`
- `analysis_date`
- `generated_at`
- `status`
- `llm_provider`
- `deep_think_llm`
- `quick_think_llm`
- `output_language`
- `config_json`
- `raw_report_dir`
- `complete_report_path`
- `source_type` (`imported`, `generated`)

### `run_sections`

- `id`
- `run_id`
- `section_type`
- `title`
- `source_file`
- `content_markdown`
- `sort_order`

### `signals`

- `id`
- `run_id`
- `final_signal`
- `rating_text_raw`
- `thesis_summary`
- `entry_zone`
- `stop_zone`
- `target_zone`

### `price_bars`

- `ticker`
- `trading_date`
- `open`
- `high`
- `low`
- `close`
- `volume`
- `vendor`

### `signal_outcomes`

- `id`
- `run_id`
- `horizon_days`
- `close_at_signal`
- `close_at_horizon`
- `return_pct`
- `direction_correct`
- `max_drawdown_pct`
- `benchmark_return_pct`
- `alpha_return_pct`

### `jobs`

- `id`
- `run_id` nullable
- `job_type`
- `status`
- `requested_by`
- `started_at`
- `completed_at`
- `error_message`
- `log_excerpt`

## Integration Approach with TradingAgents

### Preferred Path

Import truc tiep:

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
```

Va chay nhu service layer ben trong backend.

### Why not CLI wrapping

- CLI duoc toi uu cho human terminal experience, khong phai web orchestration.
- Import API giup kiem soat config, logs, errors, va output lifecycle tot hon.
- Giam mong manh khi CLI formatting thay doi.

## Processing Flow

### Historical Import Flow

1. User bam `Import existing reports`
2. Ingestion service scan thu muc `reports/`
3. Moi report duoc parse metadata va signal
4. Section markdown duoc luu vao `run_sections`
5. Accuracy engine tinh outcome neu da co price data

### New Analysis Flow

1. User tao request tu `Run Center`
2. Backend tao job `queued`
3. Worker khoi tao `TradingAgentsGraph` voi config duoc chon
4. Worker chay `propagate(ticker, analysis_date)`
5. Raw artifacts duoc luu / dong bo
6. Ingestion service parse va normalize run moi
7. Accuracy engine tinh ket qua
8. UI nhan status `succeeded` va hien report

## Parsing Strategy

Can co 2 tang parser:

- `stable parser`: dua tren file path va section naming (`1_analysts`, `5_portfolio`, ...)
- `heuristic parser`: dua tren regex/heading de lay `Rating`, summary, support/resistance, ...

Nguyen tac:

- luon luu `raw text`
- normalize neu parse duoc
- neu parse that bai, khong mat report; chi mat mot phan analytics nang cao

## Accuracy Rules

De xuat rule ban dau:

- `BUY` dung khi return sau horizon > 0
- `SELL` dung khi return sau horizon < 0
- `HOLD` dung khi return trong bien do cau hinh, vi du `-2%` den `+2%`

He thong phai cho phep doi rule sau nay qua config de tranh khoa chat logic nghien cuu.

## API Surface (Draft)

- `GET /reports`
- `GET /reports/{id}`
- `GET /reports/{id}/chart`
- `GET /signals`
- `GET /analytics/accuracy`
- `POST /runs`
- `GET /jobs/{id}`
- `POST /imports/reports`

## Security and Reliability

- Validate input ticker/date/provider truoc khi tao job
- Gioi han tan suat tao run moi
- Bao ve API keys o backend, khong expose ra frontend
- Log loi co cau truc de debug model/data issues
- Co timeout va retry policy cho background jobs

## Deployment Recommendation

### Local / Prototype

- FastAPI + SQLite + filesystem storage
- 1 worker process
- React/Next frontend

### Team Use / Light Production

- FastAPI + PostgreSQL
- Redis + RQ/Celery worker
- Reverse proxy + persistent storage

## Key Architectural Decisions

1. Chon import truc tiep `TradingAgentsGraph` thay vi wrap CLI.
2. Chon dual-storage: raw artifacts + normalized relational data.
3. Chon background job model cho new analysis runs.
4. Chon accuracy engine rieng thay vi tinh on-the-fly cho moi request.
5. Chon parser resilient voi markdown bien dong.

## Risks

- Output report phu thuoc model va ngon ngu, parser de vo hon JSON schema.
- Chay LLM lau va ton chi phi, can UX cho queue/trang thai.
- Data price neu thay doi vendor co the lam metrics khong dong nhat.
- Neu support multi-user sau nay, can bo sung auth va audit trail.

## Recommended Implementation Sequence

1. Xay ingestion + schema + list/detail API.
2. Them report detail UI va chart overlay.
3. Them run orchestration + jobs.
4. Them accuracy engine + compare analytics.
5. Toi uu parser va bo sung structured extraction.
