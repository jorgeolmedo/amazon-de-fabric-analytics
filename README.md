# Amazon DE Fabric Analytics

A portfolio analytics-engineering project modeling Amazon DE marketplace orders, traffic/ads, and FBA inventory snapshots into a governed KPI mart with automated quality checks and CI.

## Architecture

- **Ingestion (`src/ingest/generate_amazon_de.py`):** Generates reproducible synthetic Amazon DE feeds (`orders`, `traffic_ads`, `inventory`).
- **Warehouse & SQL Mart (`src/ingest/build_warehouse.py`, `sql/models/marts/mart_asin_daily_kpis.sql`):** Builds staging tables and `mart_asin_daily_kpis` in DuckDB with explicit grain (`order_date`, `marketplace_id`, `asin`), safe division, and contribution margin.
- **Data Contracts (`src/quality/contracts.py`):** Validates grain uniqueness, non-null keys, non-negative volumes, and margin bounds.
- **Semantic Layer (`semantic_layer/metrics.yml`):** Documents KPI formulas, grain, and ownership for Fabric/Power BI alignment.

## Quickstart

```bash
uv sync --frozen
uv run python src/ingest/generate_amazon_de.py
uv run python src/ingest/build_warehouse.py
uv run ruff check .
uv run pytest -q