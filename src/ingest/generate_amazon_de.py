from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def generate_amazon_de_data(
    out_dir: Path = Path("data/sample"),
    days: int = 90,
    seed: int = 42,
) -> dict[str, Path]:
    rng = np.random.default_rng(seed)
    out_dir.mkdir(parents=True, exist_ok=True)

    products = [
        {"asin": "B0DE001", "category": "Food", "base_price": 14.99, "cogs": 4.80, "base_sessions": 420},
        {"asin": "B0DE002", "category": "Natural Cosmetics", "base_price": 24.50, "cogs": 7.20, "base_sessions": 260},
        {"asin": "B0DE003", "category": "Household Goods", "base_price": 19.90, "cogs": 6.40, "base_sessions": 340},
        {"asin": "B0DE004", "category": "Food", "base_price": 11.49, "cogs": 3.50, "base_sessions": 510},
        {"asin": "B0DE005", "category": "Household Goods", "base_price": 29.99, "cogs": 10.10, "base_sessions": 190},
    ]

    dates = pd.date_range("2026-09-01", periods=days, freq="D")
    order_rows: list[dict] = []
    traffic_rows: list[dict] = []
    inventory_rows: list[dict] = []

    for prod in products:
        stock = int(rng.integers(450, 950))
        for i, d in enumerate(dates):
            # Mild weekly seasonality + small random noise
            weekly = 1.15 if d.dayofweek in (5, 6) else 0.96
            season = 1.0 + 0.12 * np.sin(2 * np.pi * i / 30.0)

            sessions = max(20, int(rng.poisson(prod["base_sessions"] * weekly * season)))
            page_views = int(sessions * rng.uniform(1.35, 1.85))
            conv_rate = float(np.clip(rng.normal(0.085, 0.015), 0.02, 0.18))

            demand = int(round(sessions * conv_rate))
            units_ordered = min(demand, stock)
            stock = max(0, stock - units_ordered)

            # Periodic restock every ~25 days
            if i > 0 and i % 25 == 0:
                stock += int(rng.integers(350, 650))

            price = round(prod["base_price"] * float(rng.uniform(0.92, 1.05)), 2)
            gross_sales = round(units_ordered * price, 2)
            refund_units = int(rng.binomial(units_ordered, 0.04)) if units_ordered > 0 else 0
            refunds = round(refund_units * price, 2)

            fba_fee = round(units_ordered * 3.10, 2)
            referral_fee = round(gross_sales * 0.15, 2)
            cogs = round(units_ordered * prod["cogs"], 2)

            ad_spend = round(sessions * float(rng.uniform(0.18, 0.42)), 2)

            order_rows.append(
                {
                    "order_date": d.strftime("%Y-%m-%d"),
                    "marketplace_id": "DE",
                    "asin": prod["asin"],
                    "category": prod["category"],
                    "units_ordered": units_ordered,
                    "gross_sales_eur": gross_sales,
                    "refunds_eur": refunds,
                    "cogs_eur": cogs,
                    "fba_fees_eur": fba_fee,
                    "referral_fees_eur": referral_fee,
                }
            )
            traffic_rows.append(
                {
                    "report_date": d.strftime("%Y-%m-%d"),
                    "marketplace_id": "DE",
                    "asin": prod["asin"],
                    "sessions": sessions,
                    "page_views": page_views,
                    "ad_spend_eur": ad_spend,
                }
            )
            inventory_rows.append(
                {
                    "snapshot_date": d.strftime("%Y-%m-%d"),
                    "marketplace_id": "DE",
                    "asin": prod["asin"],
                    "sellable_units": stock,
                }
            )

    paths = {
        "orders": out_dir / "amazon_de_orders.csv",
        "traffic": out_dir / "amazon_de_traffic_ads.csv",
        "inventory": out_dir / "amazon_de_inventory.csv",
    }
    pd.DataFrame(order_rows).to_csv(paths["orders"], index=False)
    pd.DataFrame(traffic_rows).to_csv(paths["traffic"], index=False)
    pd.DataFrame(inventory_rows).to_csv(paths["inventory"], index=False)
    return paths


if __name__ == "__main__":
    created = generate_amazon_de_data()
    for name, path in created.items():
        print(f"{name}: {path}")