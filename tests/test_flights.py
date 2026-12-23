import pandas as pd
import pytest

from analysis import buffer_effect
from download import COLUMNS, tidy
from run_sql import connect, query

con = connect()
f = con.execute("SELECT * FROM houston.flights").df()
t = con.execute("SELECT * FROM houston.turnarounds").df()


def test_every_flight_touches_houston_once():
    assert (f["origin"].isin(["IAH", "HOU"]) | f["dest"].isin(["IAH", "HOU"])).all()
    assert not f.duplicated(["flight_date", "airline", "flight_number", "origin", "sched_dep"]).any()


def test_twelve_full_months():
    d = pd.to_datetime(f["flight_date"])
    assert d.dt.date.nunique() == 365


def test_scorecard_matches_pandas():
    s = query(con, "02_airline_scorecard.sql").set_index(["airline", "airport"])
    d = f[(f["airline"] == "UA") & (f["origin"] == "IAH")]
    ok = ~d["cancelled"] & ~d["diverted"] & (d["arr_delay"] < 15).fillna(False)
    assert s.loc[("UA", "IAH"), "on_time_arrival_pct"] == pytest.approx(100 * ok.mean(), abs=0.051)


def test_turnarounds_match_a_pandas_rebuild():
    d = f[f["tail_number"].notna()].sort_values(["tail_number", "flight_date", "sched_dep", "sched_arr", "flight_number"])
    p = d.groupby("tail_number").shift(1)
    m = d["origin"].isin(["IAH", "HOU"]) & (p["dest"] == d["origin"]) & (p["flight_date"] == d["flight_date"]) & ~d["cancelled"] \
        & (p["cancelled"] == False) & (p["diverted"] == False) & p["arr_delay"].notna() & d["dep_delay"].notna() \
        & (d["sched_dep"] - p["sched_arr"]).between(20, 240)  # noqa: E712
    assert m.sum() == len(t)


def test_more_ground_time_means_fewer_late_departures():
    r = query(con, "04_recovery.sql")["left_late_pct"]
    assert r.is_monotonic_decreasing
    assert buffer_effect(t)["ci95"][1] < 0


def test_time_conversion():
    row = {c: 0 for c in COLUMNS} | {"FlightDate": "2026-01-01", "Reporting_Airline": "XX", "Tail_Number": "N1",
                                    "Origin": "IAH", "Dest": "DFW", "CRSDepTime": 1345, "CRSArrTime": 5}
    d = tidy(pd.DataFrame([row, row | {"Origin": "JFK"}]))
    assert len(d) == 1 and d["sched_dep"].iloc[0] == 825 and d["sched_arr"].iloc[0] == 5
