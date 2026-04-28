# Story 1.1 - Define persistence schema

## Status

ready-for-dev

## Story

As a developer,
I want a persistence schema for runs, sections, signals, jobs, and outcomes,
so that the application can store raw and normalized report data consistently.

## Why this story first

Day la story mo khoa toan bo MVP. Neu chua co schema luu tru on dinh, cac story scanner, parser, report API, va analytics deu se bi tre hoac phai viet lai.

## Acceptance Criteria

- Schema bao gom `analysis_runs`, `run_sections`, `signals`, `price_bars`, `signal_outcomes`, va `jobs`
- Co migration hoac initialization path cho local development
- Co the luu `source_type`, `raw_report_dir`, va `complete_report_path`

## Implementation Notes

- Uu tien SQLite cho prototype, nhung schema phai de chuyen len PostgreSQL.
- Tach ro giua raw artifact references va normalized relational fields.
- Dat nen cho import flow truoc, sau do moi toi uu cho run orchestration.

## Suggested Deliverables

- ORM models hoac SQL schema definitions
- Initial migration
- Seed/init path cho local development
- Ghi chu mapping giua report artifacts va database tables
