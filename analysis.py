"""Statistics and charts. Run: python analysis.py"""
import json
from pathlib import Path

import matplotlib
import pandas as pd
import statsmodels.formula.api as smf

from run_sql import connect, query

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).parent


def buffer_effect(t: pd.DataFrame) -> dict:
    """Percentage-point change in late departures per 15 extra minutes on the ground,
    comparing turns with the same airline, airport, hour, month and inbound delay."""
    m = t[t["inbound_delay"].between(15, 59) & t["ground_time"].between(40, 120)].copy()
    m["late"], m["g15"] = m["left_late"].astype(int) * 100, m["ground_time"] / 15
    m["month"] = pd.to_datetime(m["flight_date"]).dt.strftime("%Y-%m")
    m["operation"] = m["airline"] + "-" + m["airport"]
    fit = smf.ols("late ~ g15 + inbound_delay + C(operation) + C(dep_hour) + C(month)", m) \
        .fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(m["flight_date"])[0]})
    lo, hi = fit.conf_int().loc["g15"]
    return {"turnarounds": len(m), "points_per_15_min": round(fit.params["g15"], 1), "ci95": [round(lo, 1), round(hi, 1)]}


def main():
    con = connect()
    hourly, recovery = query(con, "01_hourly_delays.sql"), query(con, "04_recovery.sql")
    t = con.execute("SELECT * FROM houston.turnarounds").df()
    one = lambda q: con.execute(q).fetchone()
    dep = "FROM houston.flights WHERE origin IN ('IAH', 'HOU')"
    causes = con.execute(f"SELECT SUM(late_aircraft_delay) late_aircraft, SUM(carrier_delay) carrier, SUM(nas_delay) air_traffic_system, "
                         f"SUM(weather_delay) extreme_weather, SUM(security_delay) security {dep}").df().iloc[0]
    big = t[t["inbound_delay"].between(15, 60)].groupby(["airline", "airport"]).agg(
        turnarounds=("left_late", "size"), median_ground_time=("ground_time", "median"), passed_on_pct=("left_late", "mean"))
    big["passed_on_pct"] = (100 * big["passed_on_pct"]).round(1)
    big = big[big["turnarounds"] >= 500].sort_values("passed_on_pct")
    out = {"flights": one("SELECT COUNT(*) FROM houston.flights")[0],
           "departures": one(f"SELECT COUNT(*) {dep}")[0],
           "period": [str(x)[:10] for x in one("SELECT MIN(flight_date), MAX(flight_date) FROM houston.flights")],
           "delay_minutes_by_cause_pct": (100 * causes / causes.sum()).astype(float).round(1).to_dict(),
           "recovery": recovery.to_dict("records"), "buffer_effect": buffer_effect(t),
           "airlines": big.reset_index().to_dict("records")}
    (ROOT / "reports/results.json").write_text(json.dumps(out, indent=2))

    fig, ax = plt.subplots(figsize=(8.5, 4))
    b = ax.bar([s[3:] for s in recovery["scheduled_ground_time"]], recovery["left_late_pct"],
               color=["#c92a2a", "#c92a2a", "#e8590c", "#f59f00", "#0b7285"])
    ax.bar_label(b, fmt="%.0f%%", padding=3)
    ax.set(ylim=(0, 112), ylabel="Next flight leaves 15+ min late, %", xlabel="Scheduled time on the ground in Houston",
           title="After landing 30-59 minutes late, ground time decides the next flight")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "reports/recovery.png", dpi=130)

    fig, ax = plt.subplots(figsize=(8.5, 4))
    for a, c, n in (("HOU", "#c92a2a", "HOU (Hobby)"), ("IAH", "#0b7285", "IAH (Bush Intercontinental)")):
        h = hourly[hourly["airport"] == a]
        ax.plot(h["dep_hour"], h["late_departure_pct"], color=c, lw=2.2, marker="o", ms=4, label=n)
    ax.set(ylim=(0, None), xticks=range(5, 24), xlabel="Scheduled departure hour", ylabel="Leaving 15+ min late, %", title="Delays build through the day")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "reports/by_hour.png", dpi=130)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
