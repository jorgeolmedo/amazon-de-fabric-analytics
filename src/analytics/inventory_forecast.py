from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


def compute_inventory_alerts(
    db_path: Path = Path("amazon_de.duckdb"),
    out_csv: Path = Path("data/processed/inventory_alerts.csv"),
    lead_time_days: int = 14,
    safety_days: int = 7,
) -> pd.DataFrame:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))

    query = f"""
    WITH daily_demand AS (
        SELECT
            marketplace_id,
            asin,
            category,
            order_date,
            units_ordered,
            sellable_units,
            contribution_margin_eur,
            AVG(units_ordered) OVER (
                PARTITION BY marketplace_id, asin
                ORDER BY order_date
                ROWS BETWEEN 13 PRECEDING AND CURRENT ROW
            ) AS avg_daily_units_14d
        FROM mart_asin_daily_kpis
    ),
    latest AS (
        SELECT *,
            ROW_NUMBER() OVER (
                PARTITION BY marketplace_id, asin
                ORDER BY order_date DESC
            ) AS rn
        FROM daily_demand
    )
    SELECT
        marketplace_id,
        asin,
        category,
        order_date AS snapshot_date,
        sellable_units,
        ROUND(avg_daily_units_14d, 2) AS avg_daily_units_14d,
        ROUND(sellable_units / NULLIF(avg_daily_units_14d, 0), 1) AS days_of_cover,
        ROUND(avg_daily_units_14d * {lead_time_days + safety_days}, 0) AS reorder_point_units,
        CASE
            WHEN sellable_units <= avg_daily_units_14d * {lead_time_days} THEN 'URGENT_REORDER'
            WHEN sellable_units <= avg_daily_units_14d * {lead_time_days + safety_days} THEN 'WATCH_REORDER'
            ELSE 'HEALTHY'
        END AS inventory_status
    FROM latest
    WHERE rn = 1
    ORDER BY days_of_cover ASC;
    """

    alerts_df = con.execute(query).df()
    con.close()

    alerts_df.to_csv(out_csv, index=False)
    return alerts_df


if __name__ == "__main__":
    df = compute_inventory_alerts()
    print(df.to_string(index=False))