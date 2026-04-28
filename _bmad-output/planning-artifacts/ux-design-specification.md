# UX Design Specification: WebTradingAgents

## Product Experience Goal

WebTradingAgents phai tao cam giac nhu mot trading research desk nho gon: ro rang, tap trung, co nhiet do thong tin cao, nhung khong ngop. Nguoi dung phai di tu cau hoi "hom nay agents nghi gi" sang "agents da dung den dau" trong mot luong dieu huong lien mach.

## Primary UX Promise

- Xem report nhanh
- Tao report moi de dang
- Hieu signal tren chart ngay lap tuc
- Danh gia do chinh xac ma khong can roi khoi app

## Primary Personas

### 1. Research Operator

Can truy cap lich su report, mo chi tiet nhanh, va khoi tao run moi.

### 2. Signal Evaluator

Can xem signal tren chart va kiem chung outcome theo horizon.

### 3. Model Comparator

Can so sanh nhieu lan run theo ticker, model, va timeframe.

## Core Experience Principles

### 1. Chart First, Report Second

Signal va ket qua cua no tren gia la trung tam. Markdown report la lop giai thich, khong phai diem bat dau.

### 2. Dense but Legible

UI co the chua nhieu thong tin, nhung phai co cap bac thi giac ro: signal, ticker, date, outcome, thesis.

### 3. Research Desk Feel

Visual language nen nghiem tuc, co tinh phan tich, khong giong dashboard generic. Uu tien tone trung tinh, sau, tap trung du lieu.

### 4. Progressive Disclosure

Trang tong quan chi show nhung gi can de quyet dinh mo chi tiet. Noi dung markdown dai duoc chia tab/section/co the thu gon.

## Information Architecture

- Dashboard
- Reports
- Report Detail
- Compare
- Accuracy Lab
- Run Center
- Settings

## Key Screens

### Dashboard

Muc dich: tong quan nhanh hoat dong gan day.

Noi dung chinh:

- KPI cards: tong report, signal distribution, 5d accuracy, jobs dang chay
- recent reports table
- top tickers / hot tickers
- mini accuracy trend
- CTA tao report moi

### Reports

Muc dich: tim va loc report.

Noi dung chinh:

- bang report voi cột:
  - ticker
  - analysis date
  - generated time
  - final signal
  - provider/model
  - 5d outcome
  - 20d outcome
- bo loc ben tren:
  - ticker
  - signal
  - date range
  - provider/model
- quick actions:
  - open detail
  - compare

### Report Detail

Muc dich: xem mot report nhu mot workspace nghien cuu.

Bo cuc de xuat:

- hero strip:
  - ticker
  - final signal badge
  - analysis date
  - generated time
  - provider/model
- chart module:
  - candlestick chart
  - marker signal
  - outcome toggle theo horizon
- summary rail:
  - thesis tom tat
  - support/resistance neu co
  - risk notes
  - outcome cards
- tabbed content:
  - analysts
  - research
  - trader
  - risk
  - portfolio decision

### Compare

Muc dich: so sanh nhieu reports.

Noi dung:

- multi-select reports
- chart overlay marker
- bang so sanh signal, thesis, return, drawdown
- bo loc theo same ticker / same model / same month

### Accuracy Lab

Muc dich: danh gia hieu qua.

Noi dung:

- line/bar trend accuracy theo thoi gian
- bang tong hop theo ticker
- bang tong hop theo model
- horizon switcher `1d`, `5d`, `20d`
- phan xem cac signal sai nhieu nhat

### Run Center

Muc dich: tao va theo doi run moi.

Noi dung:

- form tao run:
  - ticker
  - analysis date
  - provider
  - deep model
  - quick model
  - analysts selection
  - output language
- jobs table:
  - queued/running/succeeded/failed
- log panel / progress stepper

## Key User Flows

### Flow 1: Review a Historical Signal

1. User vao `Reports`
2. Loc theo ticker
3. Chon report
4. Mo `Report Detail`
5. Xem signal tren chart
6. Doc final decision va outcome

### Flow 2: Generate a New Report

1. User vao `Run Center`
2. Dien ticker va config
3. Submit run
4. Theo doi status
5. Sau khi thanh cong, mo report detail

### Flow 3: Compare Agent Performance

1. User chon nhieu reports tu `Reports`
2. Bam `Compare`
3. Xem overlay signal + bang metrics
4. Rut ra nhan dinh theo model/horizon

## Interaction Patterns

### Signal Badge System

- `BUY`: xanh la co chieu sau, noi bat nhung khong neon
- `SELL`: do dat, ro rang
- `HOLD`: xam-amber trung tinh

### Chart Markers

- marker shape khac nhau cho signal types
- hover hien report metadata va summary ngan
- click marker mo report hoac side drawer

### Long-form Content Handling

- markdown khong dump nguyen khoi ngay tu dau
- show summary + sections collapse/expand
- sticky outline de nhay nhanh den section

## Visual Direction

### Mood

- analytical
- composed
- intentional
- slightly institutional

### Color System

- nen sang hoac xam-nhat co texture rat nhe
- panel mau than/xanh slate/ink cho khoi du lieu quan trong
- dung mau signal de tao emphasis, khong dung qua nhieu accent phu

### Typography

- heading: mot serif hoac grotesk co ca tinh de tao chat research journal
- body: sans ro, de doc markdown dai
- data figures: monospaced numerals cho gia, return, date

### Motion

- staggered reveal nhe khi load dashboard cards
- chart/data fade-in co kiem soat
- khong dung micro-animation du thua

## Responsive Behavior

### Desktop

- Report Detail dung layout 2 cot: chart/content + summary rail
- Compare uu tien table + chart song song

### Tablet

- summary rail chuyen xuong duoi chart
- tabs van giu duoc

### Mobile

- Reports list doi thanh cards compact
- Report Detail uu tien hero > chart > outcome > tabs
- compare giam bot cot va uu tien swipe/stack

## Accessibility

- mau signal khong la kenh duy nhat; phai co text va icon/shape
- keyboard navigable cho table, tabs, filters
- tooltip co alternative panel cho thiet bi khong hover
- contrast dat muc doc tot cho du lieu tai chinh

## UX Risks

- Qua nhieu markdown de gay met moi thong tin
- Chart va table cung luc de dan den roi mat neu khong co hierarchy ro
- Accuracy metric co the bi hieu sai neu rule khong minh bach

## UX Recommendations for MVP

1. Uu tien `Reports`, `Report Detail`, `Run Center`.
2. Dua `Accuracy Lab` vao ban MVP nhe, tap trung 2-3 metric de hieu.
3. Dung side panel/accordion cho noi dung report dai.
4. Lam chart marker va outcome cards that tot vi day la tam gia tri cua app.

## Suggested Sitemap

- `/`
- `/reports`
- `/reports/:id`
- `/compare`
- `/accuracy`
- `/runs`
- `/settings`

## MVP Screen Priorities

1. Reports list
2. Report detail
3. Run center
4. Accuracy summary
5. Compare view
