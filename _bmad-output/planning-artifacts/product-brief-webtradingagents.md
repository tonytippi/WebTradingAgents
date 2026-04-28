# Product Brief: WebTradingAgents

## Executive Summary

WebTradingAgents la mot web app giup nguoi dung van hanh, theo doi, va danh gia `TradingAgents` thuan tien hon so voi CLI hien tai. Thay vi chay tung lan phan tich va doc cac file markdown roi rac, san pham se tap trung hoa lich su report, quyet dinh giao dich, bieu do gia, va ket qua sau du bao de nguoi dung nhanh chong tra loi cau hoi quan trong nhat: agent da khuyen nghi gi, tai sao, va khuyen nghi do co dung trong thuc te khong.

San pham huong den vai tro "research and validation cockpit" cho `TradingAgents`. Nguoi dung co the xem report theo ngay, tao report moi voi du lieu moi nhat, va so sanh cac du bao `BUY/SELL/HOLD` tren bieu do gia de danh gia do chinh xac cua agent theo ticker, horizon, model, va thoi diem thi truong.

## Problem Statement

`TradingAgents` da co nang luc tao bao cao phan tich rat manh, nhung trai nghiem hien tai van mang tinh nghien cuu thu cong:

- Ket qua chinh nam trong cac thu muc report va file markdown, kho tra cuu theo lich su.
- Khong co dashboard tap trung de xem cac report theo ticker, ngay, hay tin hieu cuoi cung.
- Khong co lop orchestration don gian de tao report moi tu web.
- Khong co co che mac dinh de chuan hoa `BUY/SELL/HOLD` thanh du lieu co the chart va danh gia.
- Khong co cong cu so sanh agent signal voi bien dong gia that de biet agent nao huu ich trong thuc te.

## Product Vision

Xay dung mot web app giup bien `TradingAgents` thanh mot he thong de:

- theo doi report va quyet dinh theo thoi gian,
- quan sat signal tren bieu do gia,
- tao va quan ly phien phan tich moi,
- danh gia hieu qua va do tin cay cua agent tren du lieu thi truong that.

## Target Users

### 1. AI Trading Researcher

Muon xem lai cac lan chay agent, so sanh ket qua giua nhieu ticker, model, va thoi diem, de nghien cuu chat luong he thong.

### 2. Power User / Operator

Muon tao report moi nhanh, theo doi tien trinh chay, xem output co cau truc, va khong can dung CLI truc tiep.

### 3. Strategy Evaluator

Muon biet signal `BUY/SELL/HOLD` co dung hay khong sau `T+1`, `T+5`, `T+20`, cung voi drawdown va return gia lap neu follow signal.

## User Outcomes

- Xem report theo ngay va ticker trong duoi 10 giay.
- Tao report moi ma khong can mo terminal.
- Xem duoc vi tri signal tren chart va outcome sau signal.
- So sanh nhieu lan du bao de hieu agent nao dang hieu qua.
- Tu tin hon khi su dung `TradingAgents` cho research va validation.

## Core Jobs To Be Done

- "Cho toi xem tat ca report cho BTC-USD trong 30 ngay qua."
- "Tao mot report moi cho NVDA voi du lieu moi nhat."
- "Overlay tat ca du bao BUY/SELL/HOLD len chart gia de xem agent dung den dau."
- "So sanh do chinh xac cua model A va model B tren cung ticker."
- "Mo report cu the va doc ly do tai sao portfolio manager dua ra quyet dinh cuoi."

## Scope

### In Scope for MVP

- Ingest lich su report tu thu muc `reports/` cua `TradingAgents`.
- Parse metadata co ban: ticker, thoi gian tao, signal cuoi, duong dan report, config chinh.
- Dashboard/list view cho report theo ticker, ngay, signal.
- Trang chi tiet report voi cac section analysts, research, trader, risk, va final decision.
- Chuc nang tao report moi tu web app.
- Chart overlay signal tren gia.
- Tinh accuracy co ban theo horizon.

### Out of Scope for MVP

- Dat lenh giao dich that.
- Quan ly portfolio tien that.
- Fully automated strategy execution.
- Forecast calibration phuc tap hoac ranking theo machine learning.
- Multi-user enterprise permissions o muc sau.

## Key Features

### 1. Historical Report Explorer

Nguoi dung co the duyat lich su report theo ticker, ngay phan tich, thoi diem run, signal, va model/provider.

### 2. Report Detail Workspace

Moi report co mot trang chi tiet hien:

- metadata va config,
- summary va final signal,
- noi dung analyst/research/trader/risk/portfolio,
- cac muc ho tro/khang cu neu parse duoc,
- chart gia lien ket voi signal.

### 3. Run Center

Cho phep tao report moi bang cach nhap ticker, analysis date, provider/model, analyst selection, va cac tuy chon cau hinh chinh.

### 4. Signal Overlay & Validation

Hien marker `BUY/SELL/HOLD` tren candlestick chart, co tooltip va lien ket ve report goc.

### 5. Accuracy Lab

Tinh va hien thi:

- directional accuracy,
- return sau signal,
- max drawdown,
- alpha vs benchmark neu co,
- so sanh theo ticker/model/horizon.

## Functional Requirements

1. He thong phai import duoc cac report lich su tu `TradingAgents/reports/`.
2. He thong phai parse va normalize final rating thanh `BUY`, `SELL`, hoac `HOLD`.
3. He thong phai luu duoc ca raw artifact path va normalized metadata.
4. He thong phai cho phep user loc report theo ticker, ngay, signal, model.
5. He thong phai cho phep mo trang chi tiet cho tung report.
6. He thong phai cho phep user tao report moi tu giao dien web.
7. He thong phai hien thi trang thai job: queued, running, succeeded, failed.
8. He thong phai link duoc signal voi du lieu gia de ve len chart.
9. He thong phai tinh accuracy theo horizon do admin cau hinh.
10. He thong phai cho phep so sanh nhieu report tren cung mot chart.

## Non-Functional Requirements

- Ket qua import va xem report phai nhanh cho khoi luong nho den trung binh.
- Parser phai chiu duoc markdown output khong hoan toan on dinh.
- He thong phai retry va surface loi ro rang khi job chay `TradingAgents` that bai.
- Kien truc phai mo rong duoc cho nhieu ticker, nhieu model, va nhieu lan run.
- UI phai tot tren desktop va su dung duoc tren mobile.

## Success Metrics

- Thoi gian tim va mo mot report cu giam dang ke so voi doc file thu cong.
- Ty le run moi thanh cong thong qua UI dat muc chap nhan duoc.
- User co the tra loi "signal nay dung khong" trong mot man hinh duy nhat.
- Co the so sanh hieu qua agent theo ticker/model/horizon ma khong can thao tac ngoai he thong.

## Risks and Open Questions

- Output markdown co the thay doi theo model, ngon ngu, hoac prompt.
- Logic cham dung/sai cho `HOLD` can duoc dinh nghia ro.
- Nguon du lieu gia dung de cham accuracy can thong nhat timezone va vendor.
- Chay report moi se ton token va thoi gian, can quan ly queue va gioi han.
- Mot so truong thong tin nhu confidence hien chua co cau truc ro rang.

## Product Recommendation

Nen xay dung MVP theo 3 lop:

1. ingest lich su report,
2. run orchestration,
3. signal validation va analytics.

Cach nay tao gia tri som, giam rui ro, va tan dung truc tiep gia tri san co cua `TradingAgents` thay vi viet lai no.
