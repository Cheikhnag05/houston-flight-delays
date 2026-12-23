# Houston Flight Delays

When a plane reaches Houston late, what decides whether its next flight leaves late too?

This project uses **real public data** from the US Bureau of Transportation Statistics: all 343,659 domestic flights reported to or from IAH and HOU between November 2025 and October 2026. It is a personal project, uses no employer data, and is not affiliated with any airline.

![Late departures by scheduled ground time](reports/recovery.png)

## Findings

1. **Time on the ground decides it.** After landing 30 to 59 minutes late, a plane scheduled for under 45 minutes on the ground leaves late almost every time. With 90 minutes or more, it leaves late 27% of the time.
2. **Each extra 15 minutes of ground time goes with 18 fewer late departures per 100** (95% interval: 17.6 to 19.3), comparing the same airline, airport, hour, month and inbound delay.
3. **Late aircraft are the largest cause of delay,** with 39% of reported delay minutes. Extreme weather accounts for 5%.
4. **Delays build through the day.** At Hobby, 5% of 06:00 departures leave late, against 46% at 19:00.

![Late departures by hour](reports/by_hour.png)

## What I would tell an operations manager

Protect the ground time before the late-afternoon departures, because that is where a delayed plane is most likely to pass its delay on. Extra ground time also has a cost, since each plane flies less. I would test it on the few rotations that arrive late most often, not across the whole schedule.

## How it works

| Step | File |
|---|---|
| Download monthly files and keep Houston flights | `download.py` |
| Late departures by hour | `sql/01_hourly_delays.sql` |
| Airline scorecard | `sql/02_airline_scorecard.sql` |
| Follow each aircraft from one flight to the next with `LAG` | `sql/03_turnarounds.sql` |
| Late departures by ground time | `sql/04_recovery.sql` |
| Regression and charts | `analysis.py` |

The SQL is written for BigQuery. `run_sql.py` translates it to DuckDB, so anyone can run it without a cloud account, and the tests compare the results with separate pandas calculations. It has not been run on BigQuery itself yet. [Here is how to do that](docs/bigquery_and_looker_studio.md).

## Run it

```bash
pip install -r requirements.txt
python run_sql.py
python analysis.py
pytest                                  # 6 tests
python download.py 2025-11 2026-10      # optional: rebuilds the data, about 360 MB of downloads
```

## Limits

- Only US airlines with enough domestic traffic have to report, so international airlines are missing.
- Regional airlines fly for larger ones. SkyWest (OO), for example, appears under its own name, not the brand on the ticket.
- This shows an association. Airlines choose ground times for reasons the data does not record, such as aircraft size.
- "Late aircraft" and the other causes are reported by the airlines themselves.

Source: [BTS Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr), downloaded 23 December 2026.
