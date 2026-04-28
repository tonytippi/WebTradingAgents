# Detailed Architecture - WebTradingAgents

## 1. System Structure

WebTradingAgents nen duoc chia thanh 2 ung dung chinh va 1 lop integration:

- `backend/` - API, ingestion, jobs, analytics
- `frontend/` - report explorer, detail workspace, compare, run center
- `integrations/tradingagents/` - adapter layer noi voi repo `TradingAgents`

## 2. Recommended Repository Structure

```text
WebTradingAgents/
  backend/
    app/
      api/
        routes/
          reports.py
          runs.py
          jobs.py
          analytics.py
          imports.py
      core/
        config.py
        db.py
        logging.py
      models/
        analysis_run.py
        run_section.py
        signal.py
        price_bar.py
        signal_outcome.py
        job.py
      schemas/
        reports.py
        runs.py
        jobs.py
        analytics.py
      services/
        ingestion/
          scanner.py
          stable_parser.py
          heuristic_parser.py
          importer.py
        tradingagents/
          graph_runner.py
          config_builder.py
        market_data/
          provider.py
          cache.py
        analytics/
          outcomes.py
          aggregations.py
      workers/
        run_analysis.py
        import_reports.py
      migrations/
      tests/
  frontend/
    src/
      app/
      components/
        reports/
        chart/
        runs/
        analytics/
      features/
        reports/
        compare/
        run-center/
        accuracy/
      lib/
        api.ts
        formatters.ts
      types/
  integrations/
    tradingagents/
      README.md
      adapter-notes.md
  docs/
```

## 3. Backend Module Responsibilities

### `api/routes`

- expose HTTP endpoints
- validate request/response
- goi service layer

### `models`

- ORM/database models
- chiu trach nhiem mapping xuong database

### `schemas`

- request/response DTOs
- tach biet khoi ORM models

### `services/ingestion`

- scan report directories
- parse files
- import vao database

### `services/tradingagents`

- build runtime config
- goi `TradingAgentsGraph`
- xu ly output va error contract

### `services/market_data`

- cung cap OHLCV
- cache gia
- chuan hoa date/timezone

### `services/analytics`

- tinh outcomes
- tong hop metrics

### `workers`

- chay jobs dai
- chay import theo lo

## 4. Database Schema Detail

### 4.1 `analysis_runs`

Muc dich: dai dien cho mot report imported hoac generated.

Fields de xuat:

- `id` UUID hoac integer PK
- `ticker` varchar index
- `analysis_date` date nullable
- `generated_at` datetime index
- `status` varchar
- `source_type` varchar (`imported`, `generated`)
- `llm_provider` varchar nullable
- `deep_think_llm` varchar nullable
- `quick_think_llm` varchar nullable
- `output_language` varchar nullable
- `config_json` json/text nullable
- `raw_report_dir` text not null
- `complete_report_path` text nullable
- `created_at` datetime
- `updated_at` datetime

Indexes:

- `(ticker, generated_at desc)`
- `(status)`
- `(source_type)`

### 4.2 `run_sections`

Muc dich: luu noi dung tung phan cua report.

Fields:

- `id`
- `run_id` FK -> `analysis_runs.id`
- `section_type` varchar index
- `title` varchar
- `source_file` text
- `content_markdown` text
- `sort_order` integer
- `created_at`

Suggested section types:

- `market`
- `social`
- `news`
- `fundamentals`
- `research_bull`
- `research_bear`
- `research_manager`
- `trader`
- `risk_aggressive`
- `risk_neutral`
- `risk_conservative`
- `portfolio_decision`
- `complete_report`

### 4.3 `signals`

Muc dich: normalized final decision va tom tat giao dich.

Fields:

- `id`
- `run_id` FK unique
- `final_signal` varchar index
- `rating_text_raw` varchar
- `thesis_summary` text nullable
- `entry_zone` varchar nullable
- `stop_zone` varchar nullable
- `target_zone` varchar nullable
- `created_at`

Allowed values:

- `BUY`
- `SELL`
- `HOLD`
- `UNKNOWN`

### 4.4 `price_bars`

Muc dich: luu du lieu gia de chart va outcome calculation.

Fields:

- `id`
- `ticker` varchar index
- `trading_date` date index
- `open` numeric
- `high` numeric
- `low` numeric
- `close` numeric
- `volume` numeric nullable
- `vendor` varchar
- `created_at`

Unique constraint:

- `(ticker, trading_date, vendor)`

### 4.5 `signal_outcomes`

Muc dich: luu ket qua cham signal theo horizon.

Fields:

- `id`
- `run_id` FK
- `horizon_days` integer
- `close_at_signal` numeric
- `close_at_horizon` numeric
- `return_pct` numeric
- `direction_correct` boolean
- `max_drawdown_pct` numeric nullable
- `benchmark_return_pct` numeric nullable
- `alpha_return_pct` numeric nullable
- `created_at`

Unique constraint:

- `(run_id, horizon_days)`

### 4.6 `jobs`

Muc dich: theo doi asynchronous workflows.

Fields:

- `id`
- `run_id` FK nullable
- `job_type` varchar
- `status` varchar index
- `payload_json` json/text nullable
- `requested_by` varchar nullable
- `started_at` datetime nullable
- `completed_at` datetime nullable
- `error_message` text nullable
- `log_excerpt` text nullable
- `created_at`

## 5. API Contracts

### 5.1 GET `/reports`

Purpose:

- tra danh sach report cho report explorer

Query params:

- `ticker` optional
- `signal` optional
- `date_from` optional
- `date_to` optional
- `provider` optional
- `page` default `1`
- `page_size` default `20`
- `sort` default `generated_at_desc`

Response shape:

```json
{
  "items": [
    {
      "id": "run_123",
      "ticker": "BTC-USD",
      "analysis_date": "2026-04-26",
      "generated_at": "2026-04-26T16:49:35Z",
      "final_signal": "BUY",
      "llm_provider": "openai",
      "deep_think_llm": "gpt-5.4",
      "outcomes": {
        "5d": 2.4,
        "20d": null
      }
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 1
  }
}
```

### 5.2 GET `/reports/{id}`

Purpose:

- tra chi tiet report cho report detail screen

Response shape:

```json
{
  "id": "run_123",
  "ticker": "BTC-USD",
  "analysis_date": "2026-04-26",
  "generated_at": "2026-04-26T16:49:35Z",
  "final_signal": "BUY",
  "metadata": {
    "llm_provider": "openai",
    "deep_think_llm": "gpt-5.4",
    "quick_think_llm": "gpt-5.4-mini",
    "output_language": "Vietnamese"
  },
  "signal": {
    "rating_text_raw": "Buy",
    "thesis_summary": "...",
    "entry_zone": "75.6k-76.4k",
    "stop_zone": "71.3k",
    "target_zone": "85.2k"
  },
  "sections": [
    {
      "section_type": "market",
      "title": "Market Analyst",
      "content_markdown": "...",
      "sort_order": 10
    }
  ],
  "outcomes": [
    {
      "horizon_days": 5,
      "return_pct": 2.4,
      "direction_correct": true
    }
  ]
}
```

### 5.3 GET `/reports/{id}/chart`

Purpose:

- tra chart-ready price bars va markers

Response shape:

```json
{
  "ticker": "BTC-USD",
  "bars": [
    {
      "time": "2026-04-20",
      "open": 75000,
      "high": 78000,
      "low": 74000,
      "close": 77612
    }
  ],
  "markers": [
    {
      "time": "2026-04-26",
      "position": "aboveBar",
      "color": "#2E8B57",
      "shape": "arrowUp",
      "text": "BUY"
    }
  ]
}
```

### 5.4 POST `/imports/reports`

Purpose:

- trigger import lich su

Request shape:

```json
{
  "reports_root": "/home/sonnh/projects/tools/TradingAgents/reports"
}
```

Response shape:

```json
{
  "job_id": "job_001",
  "status": "queued"
}
```

### 5.5 POST `/runs`

Purpose:

- tao phan tich moi

Request shape:

```json
{
  "ticker": "NVDA",
  "analysis_date": "2026-04-27",
  "llm_provider": "openai",
  "deep_think_llm": "gpt-5.4",
  "quick_think_llm": "gpt-5.4-mini",
  "analysts": ["market", "news", "social", "fundamentals"],
  "output_language": "Vietnamese"
}
```

Response shape:

```json
{
  "job_id": "job_002",
  "status": "queued"
}
```

### 5.6 GET `/jobs/{id}`

Purpose:

- theo doi tien trinh job

Response shape:

```json
{
  "id": "job_002",
  "job_type": "run_analysis",
  "status": "running",
  "started_at": "2026-04-27T10:00:00Z",
  "completed_at": null,
  "error_message": null,
  "log_excerpt": "Running Market Analyst..."
}
```

### 5.7 GET `/analytics/accuracy`

Purpose:

- tong hop metrics cho dashboard va accuracy lab

Query params:

- `ticker` optional
- `provider` optional
- `horizon_days` required
- `date_from` optional
- `date_to` optional

Response shape:

```json
{
  "summary": {
    "total_signals": 42,
    "directional_accuracy": 0.62,
    "avg_return_pct": 1.8
  },
  "by_ticker": [
    {
      "ticker": "BTC-USD",
      "directional_accuracy": 0.67,
      "avg_return_pct": 2.3
    }
  ]
}
```

## 6. Integration Contract with TradingAgents

### Input Contract

Backend service canh bao va validate:

- ticker phai la string hop le
- analysis date phai parse duoc
- provider/models phai duoc whitelist

### Execution Contract

Adapter layer se:

1. load `DEFAULT_CONFIG`
2. merge user config overrides
3. khoi tao `TradingAgentsGraph`
4. chay `propagate(ticker, analysis_date)`
5. tra ve result object + artifact path context

### Failure Contract

Neu run that bai:

- job status -> `failed`
- luu stack/log excerpt
- khong tao signal record partial neu khong du artifact de import

## 7. Recommended First Build Slice

Build slice dau tien nen gom:

- DB schema
- import reports endpoint
- scanner
- stable parser cho final signal
- reports list API co du lieu imported

Day la slice nho nhat de nhanh co du lieu that trong app, giam nguy co build UI tren mock data qua lau.
