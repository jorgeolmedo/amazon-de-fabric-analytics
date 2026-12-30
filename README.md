# Amazon DE Fabric Analytics

[![CI](https://github.com/jorgeolmedo/amazon-de-fabric-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/jorgeolmedo/amazon-de-fabric-analytics/actions/workflows/ci.yml)

A portfolio analytics-engineering project modeling Amazon DE marketplace orders, traffic/ads, and FBA inventory snapshots into a governed KPI mart with automated quality checks, AI-output validation, and CI.

## Architecture

- **Ingestion (`src/ingest/generate_amazon_de.py`):** Generates reproducible synthetic Amazon DE feeds (`orders`, `traffic_ads`, `inventory`).
- **Warehouse & SQL Mart (`src/ingest/build_warehouse.py`, `sql/models/marts/mart_asin_daily_kpis.sql`):** Builds staging tables and `mart_asin_daily_kpis` in DuckDB with explicit grain (`order_date`, `marketplace_id`, `asin`), safe division, and contribution margin.
- **Data Contracts (`src/quality/contracts.py`):** Validates grain uniqueness, non-null keys, non-negative volumes, and margin bounds.
- **Inventory & Reorder Alerts (`src/analytics/inventory_forecast.py`):** Computes 14-day rolling demand, days-of-cover, reorder points, and `URGENT_REORDER` / `WATCH_REORDER` / `HEALTHY` flags.
- **Semantic Layer (`semantic_layer/metrics.yml`):** Documents KPI formulas, grain, and ownership for Fabric/Power BI alignment.
- **AI Output Reviewer (`src/ai_review/reviewer.py` & [examples](docs/ai_review_examples.md)):** Audits AI-drafted SQL and KPI notes against metric and grain rules.
- **Stakeholder Memo ([`reports/decision_memo_en.md`](reports/decision_memo_en.md)):** Executive summary of stockout and overstock trade-offs.

## Quickstart

```bash
uv sync --frozen
uv run python src/ingest/generate_amazon_de.py
uv run python src/ingest/build_warehouse.py
uv run python src/analytics/inventory_forecast.py
uv run ruff check .
uv run pytest -q
```

## Fabric & Power BI Mapping

- In production, `stg_*` and `mart_asin_daily_kpis` map to Fabric Lakehouse/Warehouse Delta tables and Power BI semantic models (Direct Lake with incremental refresh).