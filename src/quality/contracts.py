from __future__ import annotations

import pandas as pd


def validate_mart_kpis(df: pd.DataFrame) -> None:
    required = {
        "order_date",
        "marketplace_id",
        "asin",
        "units_ordered",
        "sessions",
        "net_sales_eur",
        "contribution_margin_eur",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("mart_asin_daily_kpis is empty")

    # 1. Grain check: one row per (order_date, marketplace_id, asin)
    if df.duplicated(["order_date", "marketplace_id", "asin"]).any():
        raise ValueError("Grain violation: duplicate (order_date, marketplace_id, asin) rows")

    # 2. Primary key null check
    if df[["order_date", "marketplace_id", "asin"]].isna().any().any():
        raise ValueError("Null primary key detected")

    # 3. Non-negative volume & traffic checks
    if (df["units_ordered"] < 0).any():
        raise ValueError("Negative units_ordered detected")
    if (df["sessions"] < 0).any():
        raise ValueError("Negative sessions detected")

    # 4. Sanity bound on contribution margin (catches broken FX/COGS/fee joins)
    extreme = df["contribution_margin_eur"].abs() > 1_000_000
    if extreme.any():
        raise ValueError(f"Out-of-bounds contribution_margin_eur on {int(extreme.sum())} rows")