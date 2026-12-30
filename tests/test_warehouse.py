from pathlib import Path

import duckdb

from src.ingest.build_warehouse import build_warehouse
from src.quality.contracts import validate_mart_kpis


def test_end_to_end_warehouse_and_contracts(tmp_path: Path) -> None:
    db_path = tmp_path / "test.duckdb"
    out_csv = tmp_path / "mart_asin_daily_kpis.csv"

    build_warehouse(db_path=db_path, out_csv=out_csv)

    con = duckdb.connect(str(db_path))
    df = con.execute("SELECT * FROM mart_asin_daily_kpis").df()
    con.close()

    validate_mart_kpis(df)
    assert len(df) == 450
    assert out_csv.exists()