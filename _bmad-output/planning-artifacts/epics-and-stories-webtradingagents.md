# Epics and Stories - WebTradingAgents

## Epic 1: Historical Report Foundation

### Goal

Xay dung lop du lieu nen tang de import, luu tru, va truy van report lich su tu `TradingAgents`.

### Story 1.1 - Define persistence schema

As a developer,
I want a persistence schema for runs, sections, signals, jobs, and outcomes,
so that the application can store raw and normalized report data consistently.

Acceptance Criteria:

- Schema bao gom `analysis_runs`, `run_sections`, `signals`, `price_bars`, `signal_outcomes`, va `jobs`
- Co migration hoac initialization path cho local development
- Co the luu `source_type`, `raw_report_dir`, va `complete_report_path`

### Story 1.2 - Build historical report scanner

As a research operator,
I want the system to scan the `TradingAgents/reports/` directory,
so that existing reports can be imported without manual entry.

Acceptance Criteria:

- Scanner phat hien duoc cac report directory hop le
- Lay duoc metadata co ban tu folder va file ton tai
- Bo qua va log cac report khong hop le ma khong crash toan bo import

### Story 1.3 - Parse and normalize final decisions

As a system,
I want to normalize final report decisions into `BUY`, `SELL`, or `HOLD`,
so that downstream charting and analytics use a consistent signal format.

Acceptance Criteria:

- Parse duoc `Rating` tu portfolio decision file
- Chuan hoa khong phan biet hoa thuong
- Neu parse that bai, raw content van duoc luu va report van truy cap duoc

### Story 1.4 - Persist report sections

As a user,
I want analyst, research, trader, risk, and portfolio sections stored separately,
so that the UI can render long reports in structured sections.

Acceptance Criteria:

- Luu duoc section content theo `section_type`
- Giu duoc thu tu section phuc vu hien thi
- Luu duoc source file path cho moi section

## Epic 2: Report Explorer Experience

### Goal

Cho phep nguoi dung tim, loc, va mo report lich su qua giao dien web.

### Story 2.1 - Build reports list API

As a frontend client,
I want a paginated reports API with filters,
so that the UI can browse report history efficiently.

Acceptance Criteria:

- Ho tro filter theo ticker, signal, date range
- Ho tro sort theo generated time va analysis date
- Tra ve metadata can thiet cho report list screen

### Story 2.2 - Build reports list UI

As a research operator,
I want a reports screen with filtering and quick actions,
so that I can find relevant analyses quickly.

Acceptance Criteria:

- Hien bang hoac cards report
- Co filter ticker, signal, date range
- Co quick action mo detail va them vao compare

### Story 2.3 - Build report detail API

As a frontend client,
I want a report detail endpoint,
so that the application can fetch all structured data for a single report.

Acceptance Criteria:

- Tra ve metadata, final signal, sections, va chart context co ban
- Ho tro truy cap raw path neu can debug

### Story 2.4 - Build report detail workspace UI

As a signal evaluator,
I want a structured report detail page,
so that I can understand the final recommendation and its supporting analysis.

Acceptance Criteria:

- Hien hero strip voi ticker, signal, date, model/provider
- Hien tab hoac accordion cho analysts/research/trader/risk/portfolio
- Hien summary rail va outcome cards co ban

## Epic 3: Market Data and Signal Visualization

### Goal

Gan ket signal voi du lieu gia that de user thay signal xuat hien o dau va outcome cua no.

### Story 3.1 - Integrate market price data service

As a system,
I want a market data service for OHLCV retrieval,
so that reports can be visualized against actual price history.

Acceptance Criteria:

- Lay duoc OHLCV theo ticker va date range
- Chuan hoa timezone va trading date
- Co cache hoac local persistence cho price data

### Story 3.2 - Build chart data endpoint

As a frontend client,
I want chart-ready price and marker data,
so that the report detail page can render signal overlays.

Acceptance Criteria:

- Endpoint tra ve candlestick data
- Endpoint tra ve signal marker data cho report
- Co du lieu horizon outcome co ban neu san co

### Story 3.3 - Render signal overlay on report detail

As a signal evaluator,
I want to see BUY/SELL/HOLD markers on the chart,
so that I can immediately understand the recommendation in price context.

Acceptance Criteria:

- Marker phan biet theo signal type
- Hover/click hien metadata va summary ngan
- Chart hoat dong tot tren desktop va mobile

## Epic 4: Run Center and Analysis Orchestration

### Goal

Cho phep nguoi dung tao report moi tu giao dien web va theo doi tien trinh chay.

### Story 4.1 - Create run request API

As a power user,
I want to submit a new analysis request,
so that the system can create a TradingAgents run in the background.

Acceptance Criteria:

- API nhan ticker, analysis date, provider, models, analyst selection, output language
- Input duoc validate truoc khi enqueue job
- Tao duoc job record sau khi submit

### Story 4.2 - Build background job worker

As a system,
I want a worker that runs `TradingAgentsGraph` asynchronously,
so that analysis execution does not block the web request lifecycle.

Acceptance Criteria:

- Worker khoi tao duoc graph voi config user chon
- Chay duoc `propagate(ticker, date)`
- Luu status `queued/running/succeeded/failed`
- Ghi log va error message khi that bai

### Story 4.3 - Auto-ingest completed runs

As a system,
I want completed analysis artifacts ingested automatically,
so that new reports appear in the explorer without manual steps.

Acceptance Criteria:

- Sau khi run xong, import pipeline duoc kich hoat
- Report moi xuat hien trong report list
- Signal va section data duoc normalize nhu imported reports

### Story 4.4 - Build Run Center UI

As a power user,
I want a run creation and monitoring screen,
so that I can launch and track analysis jobs from the app.

Acceptance Criteria:

- Co form tao run
- Co bang jobs voi status va timestamp
- Co panel hoac vung hien log co ban

## Epic 5: Accuracy Lab and Comparison

### Goal

Giup nguoi dung danh gia chat luong signal theo horizon, ticker, va model.

### Story 5.1 - Implement outcome calculation engine

As a system,
I want to calculate returns and directional correctness for each signal,
so that the product can evaluate real-world signal performance.

Acceptance Criteria:

- Tinh duoc return cho `T+1`, `T+5`, `T+20` hoac horizon cau hinh
- Tinh duoc dung/sai cho `BUY`, `SELL`, `HOLD`
- Luu vao `signal_outcomes`

### Story 5.2 - Build accuracy summary API

As a frontend client,
I want aggregated accuracy metrics,
so that dashboards and analytics views can query performance efficiently.

Acceptance Criteria:

- Tong hop duoc theo ticker
- Tong hop duoc theo model/provider neu co du lieu
- Ho tro query theo horizon va date range

### Story 5.3 - Build Accuracy Lab UI

As a strategy evaluator,
I want an accuracy analytics screen,
so that I can review how reliable the system has been over time.

Acceptance Criteria:

- Hien trend accuracy theo thoi gian
- Hien summary theo ticker va horizon
- Hien cac signal sai nhieu nhat hoac outcome dang chu y

### Story 5.4 - Build compare view

As a model comparator,
I want to compare multiple reports side by side,
so that I can understand differences in signals, thesis, and outcomes.

Acceptance Criteria:

- Cho phep chon it nhat hai reports
- Hien overlay signal tren chart khi hop le
- Hien bang so sanh signal, thesis tom tat, return, va drawdown neu co

## Epic 6: Hardening and Parser Resilience

### Goal

Tang do ben va kha nang mo rong cua he thong truoc output markdown khong on dinh.

### Story 6.1 - Separate stable and heuristic parsers

As a developer,
I want parser responsibilities separated,
so that stable extraction and best-effort enrichment can evolve independently.

Acceptance Criteria:

- Co stable parser cho file structure va final rating
- Co heuristic parser cho summary, support/resistance, va cac field nang cao
- Loi heuristic parser khong pha vo import flow

### Story 6.2 - Add import diagnostics

As a maintainer,
I want import diagnostics and parsing logs,
so that I can detect report shape changes early.

Acceptance Criteria:

- Log duoc ty le parse thanh cong/thanh bai
- Co the truy vet report nao gap loi parser
- Co thong tin debug toi thieu cho remediation

### Story 6.3 - Add configuration for accuracy rules

As a research lead,
I want configurable outcome rules,
so that the evaluation logic can evolve without deep code rewrites.

Acceptance Criteria:

- Bien do `HOLD` co the cau hinh
- Horizon co the them/bot qua config
- Logic rule duoc tach ro khoi presentation layer

## Delivery Recommendation

Trinh tu uu tien de implementation:

1. Epic 1
2. Epic 2
3. Epic 3
4. Epic 4
5. Epic 5
6. Epic 6

Neu can cat nho hon cho MVP rat som, co the chot pham vi den het Epic 3 truoc, sau do moi them Epic 4 va 5.
