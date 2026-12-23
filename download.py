"""Download on-time records from the US Bureau of Transportation Statistics and keep Houston flights.

python download.py 2025-11 2026-10
"""
import io
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

URL = "https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{y}_{m}.zip"
COLUMNS = {"FlightDate": "flight_date", "Reporting_Airline": "airline", "Flight_Number_Reporting_Airline": "flight_number",
           "Tail_Number": "tail_number", "Origin": "origin", "Dest": "dest", "CRSDepTime": "sched_dep", "CRSArrTime": "sched_arr",
           "DepDelayMinutes": "dep_delay", "ArrDelay": "arr_delay", "Cancelled": "cancelled", "Diverted": "diverted",
           "TaxiOut": "taxi_out", "Distance": "distance", "CarrierDelay": "carrier_delay", "WeatherDelay": "weather_delay",
           "NASDelay": "nas_delay", "SecurityDelay": "security_delay", "LateAircraftDelay": "late_aircraft_delay"}
HOUSTON = ["IAH", "HOU"]


def tidy(raw: pd.DataFrame) -> pd.DataFrame:
    d = raw[raw["Origin"].isin(HOUSTON) | raw["Dest"].isin(HOUSTON)].rename(columns=COLUMNS)[list(COLUMNS.values())].copy()
    d["flight_date"] = pd.to_datetime(d["flight_date"]).dt.date
    for c in ("sched_dep", "sched_arr"):  # HHMM to minutes after midnight
        d[c] = (d[c] // 100 * 60 + d[c] % 100).astype("int32")
    for c in ("cancelled", "diverted"):
        d[c] = d[c].astype(bool)
    for c in [c for c in d if c.endswith("delay") or c == "taxi_out"]:
        d[c] = d[c].astype("Int32")
    return d


def month(period: pd.Period) -> pd.DataFrame:
    with urlopen(URL.format(y=period.year, m=period.month), timeout=600) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = next(n for n in z.namelist() if n.endswith(".csv"))
    return tidy(pd.read_csv(z.open(name), usecols=list(COLUMNS), dtype={"Tail_Number": "str"}, encoding="latin-1", low_memory=False))


if __name__ == "__main__":
    start, end = sys.argv[1:3]
    d = pd.concat([month(p) for p in pd.period_range(start, end, freq="M")])
    d = d.sort_values(["flight_date", "airline", "flight_number", "origin", "sched_dep"]).reset_index(drop=True)
    d.to_parquet(Path(__file__).parent / "data/flights.parquet", index=False, compression="zstd")
    print(f"{len(d):,} flights")
