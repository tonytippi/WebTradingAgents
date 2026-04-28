# Sprint Plan - WebTradingAgents MVP

## Sprint Objective

Dat duoc mot MVP foundation cho phep import report lich su, luu tru du lieu co cau truc, va san sang mo duong cho report explorer.

## Planning Principle

Build theo chieu doc nho, nhung khoa duoc nen tang du lieu som. Uu tien nhung story giam rework cho cac epic sau.

## Recommended Sprint Sequence

### Sprint 1 - Foundation and Ingestion Base

Muc tieu:

- Chot persistence schema
- Import duoc report lich su
- Normalize duoc final signal
- Luu duoc section content

Stories:

1. `1-1-define-persistence-schema`
2. `1-2-build-historical-report-scanner`
3. `1-3-parse-and-normalize-final-decisions`
4. `1-4-persist-report-sections`

Definition of Done:

- Co the quet thu muc `TradingAgents/reports/`
- Co the luu mot report vao database voi sections va final signal
- Co log co ban cho report parse that bai

### Sprint 2 - Explorer APIs and Core UI

Muc tieu:

- Co report list
- Co report detail structured view
- San sang cho chart overlay

Stories:

1. `2-1-build-reports-list-api`
2. `2-3-build-report-detail-api`
3. `2-2-build-reports-list-ui`
4. `2-4-build-report-detail-workspace-ui`

Definition of Done:

- User xem va loc duoc report
- User mo duoc mot report detail voi section grouping ro rang

### Sprint 3 - Market Context and Visualization

Muc tieu:

- Gan signal voi du lieu gia
- Hien signal tren chart

Stories:

1. `3-1-integrate-market-price-data-service`
2. `3-2-build-chart-data-endpoint`
3. `3-3-render-signal-overlay-on-report-detail`

Definition of Done:

- Report detail co candlestick chart va marker signal
- User thay duoc signal trong boi canh gia

### Sprint 4 - Run Center and Orchestration

Muc tieu:

- Tao run moi tu web
- Theo doi duoc jobs

Stories:

1. `4-1-create-run-request-api`
2. `4-2-build-background-job-worker`
3. `4-3-auto-ingest-completed-runs`
4. `4-4-build-run-center-ui`

Definition of Done:

- User submit duoc run moi
- Job chay xong se xuat hien trong report explorer

### Sprint 5 - Accuracy and Comparison

Muc tieu:

- Do luong outcome cua signal
- So sanh report va model co ban

Stories:

1. `5-1-implement-outcome-calculation-engine`
2. `5-2-build-accuracy-summary-api`
3. `5-3-build-accuracy-lab-ui`
4. `5-4-build-compare-view`

Definition of Done:

- User xem duoc accuracy summary va compare it nhat hai reports

## First Story Recommendation

### Start with `1-1-define-persistence-schema`

Ly do:

- La dependency thuc te cho toan bo ingestion va query layer
- Giam rui ro schema drift khi build scanner va parser
- Tao diem neo ro rang cho backend architecture va test fixtures

## Suggested Immediate Follow-up After Story 1.1

1. `1-2-build-historical-report-scanner`
2. `1-3-parse-and-normalize-final-decisions`

Day la bo ba nho tao thanh vertical slice dau tien cho import pipeline.
