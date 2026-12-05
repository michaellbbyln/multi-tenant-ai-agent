# E-Commerce Data Pipeline & Analytics

ETL pipeline using the Olist Brazilian E-Commerce dataset: raw CSV → PostgreSQL (raw layer) → validated/typed staging layer → SQL analytics.

## Architecture
CSV (Kaggle: Olist) → raw schema (PostgreSQL, all-text) → staging schema (typed, validated, deduped) → analytics queries

## Stack
Python, pandas, SQLAlchemy, PostgreSQL

## Key engineering decisions
- Raw layer keeps all columns as TEXT to avoid ingestion failures on dirty data
- Staging layer enforces types, NOT NULL constraints on required business fields, and rejects invalid rows to a CSV for traceability
- Logging (file + console) for pipeline runs
- Handled a real data quality issue: `order_reviews.review_id` is not a reliable unique key — resolved with composite key + deduplication

## How to run
1. `pip install -r requirements.txt`
2. Set up `.env` (see `.env.example`)
3. `python load_all.py` (raw layer)
4. `python transform_orders_stg.py` (staging layer)
5. Run analytics queries in `sql/analytics.sql`