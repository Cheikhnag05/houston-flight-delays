"""Run the BigQuery SQL locally: sqlglot translates it to DuckDB, so no cloud account is needed."""
from pathlib import Path

import duckdb
import sqlglot

ROOT = Path(__file__).parent


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("CREATE SCHEMA houston")
    con.execute(f"CREATE VIEW houston.flights AS SELECT * FROM read_parquet('{(ROOT / 'data/flights.parquet').as_posix()}')")
    con.execute("CREATE VIEW houston.turnarounds AS " + translate("03_turnarounds.sql"))
    return con


def translate(name: str) -> str:
    return sqlglot.transpile((ROOT / "sql" / name).read_text(), read="bigquery", write="duckdb")[0]


def query(con, name):
    return con.execute(translate(name)).df()


if __name__ == "__main__":
    con = connect()
    (ROOT / "data/dashboard").mkdir(exist_ok=True)
    for n in ("01_hourly_delays", "02_airline_scorecard", "04_recovery"):
        d = query(con, f"{n}.sql")
        d.to_csv(ROOT / f"data/dashboard/{n[3:]}.csv", index=False)
        print(f"\n{n}\n{d.to_string(index=False)}")
