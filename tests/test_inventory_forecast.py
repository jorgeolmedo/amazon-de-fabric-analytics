from pathlib import Path

from src.analytics.inventory_forecast import compute_inventory_alerts
from src.ingest.build_warehouse import build_warehouse


def test_inventory_alerts_output(tmp_path: Path) -> None:
    db_path = tmp_path / "test.duckdb"
    out_mart = tmp_path / "mart.csv"
    out_alerts = tmp_path / "alerts.csv"

    build_warehouse(db_path=db_path, out_csv=out_mart)
    df = compute_inventory_alerts(db_path=db_path, out_csv=out_alerts)

    assert len(df) == 5
    assert set(df["inventory_status"]).issubset({"URGENT_REORDER", "WATCH_REORDER", "HEALTHY"})
    assert out_alerts.exists()