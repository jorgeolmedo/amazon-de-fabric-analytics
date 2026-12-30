from __future__ import annotations

from pathlib import Path

import duckdb


def build_warehouse(
    sample_dir: Path = Path("data/sample"),
    sql_path: Path = Path("sql/models/marts/mart_asin_daily_kpis.sql"),
    db_path: Path = Path("amazon_de.duckdb"),
    out_csv: Path = Path("data/processed/mart_asin_daily_kpis.csv"),
) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))

    # Load raw CSVs as staging tables
    con.execute(
        f"CREATE OR REPLACE TABLE stg_amazon_orders AS SELECT * FROM read_csv_auto('{sample_dir / 'amazon_de_orders.csv'}')"
    )
    con.execute(
        f"CREATE OR REPLACE TABLE stg_amazon_traffic_ads AS SELECT * FROM read_csv_auto('{sample_dir / 'amazon_de_traffic_ads.csv'}')"
    )
    con.execute(
        f"CREATE OR REPLACE TABLE stg_amazon_inventory AS SELECT * FROM read_csv_auto('{sample_dir / 'amazon_de_inventory.csv'}')"
    )

    # Build mart table from your SQL file
    mart_sql = sql_path.read_text(encoding="utf-8")
    con.execute(f"CREATE OR REPLACE TABLE mart_asin_daily_kpis AS {mart_sql}")

    # Export a preview CSV and print summary stats
    con.execute(
        f"COPY mart_asin_daily_kpis TO '{out_csv}' (HEADER, DELIMITER ',')"
    )
    row_count = con.execute("SELECT COUNT(*) FROM mart_asin_daily_kpis").fetchone()[0]
    total_cm = con.execute(
        "SELECT ROUND(SUM(contribution_margin_eur), 2) FROM mart_asin_daily_kpis"
    ).fetchone()[0]

    print(f"Built mart_asin_daily_kpis: {row_count} rows | Total CM: EUR {total_cm:,.2f}")
    print(f"Saved preview to: {out_csv}")
    con.close()


if __name__ == "__main__":
    build_warehouse()