---
stepsCompleted:
  - init
  - executive-summary
  - success-metrics
  - project-type
  - requirements
  - ux-alignment
  - architecture-alignment
  - nonfunctional
  - completion
inputDocuments:
  - _bmad-output/planning-artifacts/product-brief-webtradingagents.md
  - _bmad-output/planning-artifacts/architecture-webtradingagents.md
  - _bmad-output/planning-artifacts/ux-design-specification.md
workflowType: 'prd'
---

# Product Requirements Document - WebTradingAgents

**Author:** Tony
**Date:** 2026-04-27

## 1. Executive Summary

WebTradingAgents la mot web application giup nguoi dung van hanh, quan sat, va danh gia `TradingAgents` theo cach thuan tien hon so voi quy trinh CLI hien tai. San pham bien cac report markdown roi rac thanh mot he thong co cau truc de truy van, so sanh, chart hoa, va do luong ket qua theo thoi gian.

Muc tieu cua san pham la giup nguoi dung nhanh chong tra loi bon cau hoi cot loi:

- Agent da dua ra khuyen nghi gi?
- Khuyen nghi do duoc dua ra dua tren ly do nao?
- Khuyen nghi do xuat hien o dau tren bieu do gia?
- Sau mot khoang thoi gian, khuyen nghi do co dung trong thuc te khong?

WebTradingAgents se phuc vu nhu mot "research and validation cockpit" cho `TradingAgents`, ket hop ba nang luc trung tam:

- quan ly lich su report,
- tao phien phan tich moi,
- danh gia signal `BUY/SELL/HOLD` bang du lieu gia that.

## 2. Problem Statement

`TradingAgents` da co kha nang tao bao cao phan tich va quyet dinh giao dich rat manh, nhung trai nghiem hien tai van nghieng ve nghien cuu thu cong. Nguoi dung phai tu mo file markdown, tu doi chieu nhieu lan run, va gan nhu khong co cong cu mac dinh de danh gia tinh dung/sai cua cac signal.

Nhung kho khan hien tai gom:

- Report nam trong cac thu muc rieng le, kho tim lai theo ticker va ngay.
- Khong co dashboard de xem lich su signal va ket qua cua no.
- Khong co giao dien web de khoi tao report moi va theo doi trang thai run.
- Khong co normalization layer bien noi dung markdown thanh du lieu de chart va analytics.
- Khong co workflow ro rang de so sanh du bao voi bien dong gia that.

## 3. Product Goals

### 3.1 Primary Goals

- Xay dung mot giao dien web tap trung cho lich su report cua `TradingAgents`.
- Cho phep user tao report moi ma khong can dung CLI.
- Truc quan hoa signal `BUY/SELL/HOLD` tren chart gia.
- Tinh accuracy va outcome cua signal theo horizon thoi gian.
- Ho tro so sanh nhieu report theo ticker, model, va thoi diem.

### 3.2 Non-Goals

- Khong dat lenh giao dich that.
- Khong xay dung broker integration trong MVP.
- Khong tu dong hoa portfolio management tien that.
- Khong thay the engine `TradingAgents`; he thong chi orchestration va visualization tren no.

## 4. Target Users

### 4.1 AI Trading Researcher

Muon phan tich chat luong cua `TradingAgents` tren nhieu ticker, model, va thoi diem de nghien cuu tinh huu ich cua he thong.

### 4.2 Power User / Operator

Muon tao report moi, kiem tra tien trinh chay, va doc output da duoc sap xep thay vi thao tac terminal va filesystem.

### 4.3 Strategy Evaluator

Muon do luong muc do dung/sai cua signal va xem tac dong tren gia qua cac horizon nhu `T+1`, `T+5`, `T+20`.

## 5. User Jobs To Be Done

- "Cho toi xem toan bo report cua mot ticker trong 30 ngay qua."
- "Cho toi tao mot report moi cho ticker voi du lieu moi nhat."
- "Cho toi xem signal cuoi cung nam o dau tren bieu do gia."
- "Cho toi biet signal BUY/SELL/HOLD do da dung hay sai sau 5 ngay va 20 ngay."
- "Cho toi so sanh hai lan run de xem model nao dang cho ket qua tot hon."

## 6. Success Metrics

### 6.1 Product Success Metrics

- User co the tim va mo mot report lich su trong vong duoi 10 giay.
- User co the tao mot report moi tu web ma khong can CLI.
- User co the xac dinh outcome cua mot signal tren mot man hinh duy nhat.
- User co the so sanh hieu qua signal theo ticker/model/horizon ma khong can export du lieu ra ngoai.

### 6.2 MVP Metrics

- Import thanh cong cac report lich su tu thu muc `reports/`.
- Parse thanh cong final signal cho da so report co cau truc chuan.
- Hien thi duoc chart overlay cho signal va du lieu gia lien quan.
- Tinh duoc directional accuracy co ban cho horizon cau hinh san.

## 7. Product Scope

### 7.1 MVP Scope

- Historical report ingestion tu `TradingAgents/reports/`
- Report list va filtering
- Report detail workspace
- Run Center de tao report moi
- Job status tracking
- Signal overlay tren chart gia
- Accuracy summary cho nhieu horizon
- Compare view co ban cho nhieu reports

### 7.2 Post-MVP Scope

- Nang cao parser de trich xuat support/resistance va structured thesis
- Benchmark va alpha analytics nang cao
- Multi-user auth va role-based access
- Notifications khi run moi thanh cong hoac signal thay doi
- Paper portfolio simulation

## 8. Functional Requirements

### 8.1 Historical Report Ingestion

1. He thong phai scan duoc thu muc `TradingAgents/reports/` de tim report lich su.
2. He thong phai nhan dien duoc metadata co ban tu thu muc va file report, bao gom ticker, generated time, va report path.
3. He thong phai doc duoc `complete_report.md` neu ton tai va luu duong dan raw artifact.
4. He thong phai parse final decision tu cac file nhu `5_portfolio/decision.md` va normalize thanh `BUY`, `SELL`, hoac `HOLD`.
5. He thong phai luu ca raw content va normalized content de phuc vu audit/debug.

### 8.2 Report Explorer

6. He thong phai hien thi danh sach report voi cac cot toi thieu: ticker, analysis date, generated time, final signal, provider/model neu co, va outcome tom tat neu da tinh duoc.
7. He thong phai cho phep loc report theo ticker, signal, date range, va model/provider neu co du lieu.
8. He thong phai cho phep sap xep report theo generated time va analysis date.

### 8.3 Report Detail Workspace

9. He thong phai co trang chi tiet cho tung report.
10. Trang chi tiet phai hien thi final signal, metadata, chart module, va outcome cards.
11. Trang chi tiet phai hien thi noi dung theo nhom section toi thieu: analysts, research, trader, risk, portfolio decision.
12. He thong phai ho tro xem markdown dai theo kieu progressive disclosure, khong dump toan bo giao dien mot cach kho doc.

### 8.4 Run Center

13. He thong phai cho phep user tao report moi tu web form.
14. Form tao run phai ho tro toi thieu ticker, analysis date, provider, deep model, quick model, analyst selection, va output language.
15. He thong phai tao background job de chay phan tich moi.
16. He thong phai hien thi trang thai job `queued`, `running`, `succeeded`, `failed`.
17. He thong phai luu thong tin loi neu run that bai.

### 8.5 Signal Overlay & Market Validation

18. He thong phai ket noi signal cua report voi du lieu gia de ve len candlestick chart.
19. He thong phai hien marker rieng cho `BUY`, `SELL`, va `HOLD`.
20. Hover hoac click marker phai hien metadata report va summary ngan.
21. He thong phai cho phep user chuyen horizon outcome tren chart hoac detail panel.

### 8.6 Accuracy Lab

22. He thong phai tinh directional accuracy cho moi signal theo horizon cau hinh.
23. He thong phai tinh return sau signal cho moi horizon.
24. He thong phai co rule danh gia rieng cho `HOLD` dua tren bien do cau hinh.
25. He thong phai cho phep tong hop accuracy theo ticker, theo model, va theo khoang thoi gian.

### 8.7 Compare View

26. He thong phai cho phep chon nhieu report de so sanh.
27. He thong phai hien overlay signal cua nhieu report tren cung mot chart khi hop le.
28. He thong phai hien bang so sanh signal, thesis tom tat, return, va drawdown neu co.

## 9. UX Requirements

### 9.1 UX Principles

- Chart first, report second.
- Dense but legible.
- Research desk feel.
- Progressive disclosure cho noi dung markdown dai.

### 9.2 MVP Screens

- Dashboard
- Reports
- Report Detail
- Compare
- Accuracy Lab
- Run Center
- Settings

### 9.3 Key Interaction Requirements

- Signal phai luon hien thi bang ca mau sac lan nhan text/icon.
- Mobile phai uu tien report card, chart, va outcome thay vi table day du.
- Giao dien phai cho phep dieu huong nhanh giua report list, report detail, va compare.

## 10. Data and Analytics Requirements

### 10.1 Data Requirements

- He thong phai luu `analysis_runs`, `run_sections`, `signals`, `price_bars`, `signal_outcomes`, va `jobs`.
- He thong phai tach du lieu raw artifact va normalized relational data.
- He thong phai ghi nhan `source_type` de phan biet imported run va generated run.

### 10.2 Accuracy Rules

Rule ban dau cho MVP:

- `BUY` dung khi return sau horizon > 0
- `SELL` dung khi return sau horizon < 0
- `HOLD` dung khi return nam trong bien do cau hinh, vi du `-2%` den `+2%`

He thong phai cho phep dieu chinh rule nay trong phien ban sau.

## 11. Technical Requirements

- Backend nen su dung Python `FastAPI`.
- Backend phai import truc tiep `TradingAgentsGraph` thay vi phu thuoc vao CLI.
- He thong phai chay run moi thong qua background jobs.
- Database prototype co the la SQLite; huong mo rong la PostgreSQL.
- Charting layer phai ho tro candlestick + event markers.

## 12. Non-Functional Requirements

### 12.1 Reliability

- Import report khong duoc lam mat raw artifact neu parser normalize that bai.
- Background jobs phai co timeout, retry co kiem soat, va thong bao loi ro rang.

### 12.2 Performance

- Report list va detail phai phan hoi nhanh voi quy mo MVP.
- Accuracy calculations nen duoc precompute hoac cache de tranh tinh lai qua nang.

### 12.3 Maintainability

- Parser phai tach thanh lop stable parser va heuristic parser.
- He thong phai de bo sung metric moi ma khong can pha vo schema hien co.

### 12.4 Security

- API keys va provider credentials phai o backend.
- Input ticker/date/provider phai duoc validate truoc khi tao jobs.
- He thong phai han che misuse cua job creation endpoint.

### 12.5 Usability

- Giao dien phai su dung duoc tren desktop va mobile.
- Report dai phai co cau truc dieu huong ro rang.

## 13. Assumptions

- Repo `TradingAgents` co the duoc truy cap tu WebTradingAgents environment.
- Report artifacts tiep tuc ton tai duoi cau truc thu muc tuong doi on dinh.
- Co the lay du lieu gia on dinh de cham accuracy.
- User cua MVP la nguoi ky thuat hoac research-oriented, chap nhan mot muc phuc tap vua phai.

## 14. Risks and Open Questions

- Output markdown co the khong on dinh giua cac provider/model/ngon ngu.
- Can xac dinh chinh sach chot ve logic cham `HOLD`.
- Can chon nguon market data thong nhat cho phan cham accuracy.
- Chi phi va thoi gian run LLM co the anh huong trai nghiem tao report moi.
- Mot so thong tin nhu confidence score chua chac co san trong report de normalize.

## 15. Release Recommendation

Nen xay dung theo 3 phase:

### Phase 1

- Ingestion
- Report Explorer
- Report Detail

### Phase 2

- Run Center
- Jobs tracking
- New report generation

### Phase 3

- Accuracy Lab
- Compare view
- Nang cao parser va analytics

## 16. Acceptance Criteria for MVP

- Co the import report lich su tu `TradingAgents/reports/` vao he thong.
- Co the xem report theo ticker, ngay, signal trong giao dien web.
- Co the mo chi tiet mot report va xem final signal tren chart.
- Co the tao mot report moi tu Run Center va theo doi trang thai.
- Co the tinh va hien thi accuracy co ban cho it nhat mot horizon.
- Co the so sanh it nhat hai report tren compare view co ban.
