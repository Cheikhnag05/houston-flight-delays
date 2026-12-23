# Running it in BigQuery and Looker Studio

Both are free at this size. The BigQuery sandbox needs a Google account and no card.

1. In the BigQuery console, create a dataset called `houston`.
2. Create a table called `flights` by uploading `data/flights.parquet` (format Parquet, schema detected automatically).
3. Run `sql/03_turnarounds.sql` and save it as a view called `houston.turnarounds`.
4. Run `01`, `02` and `04` and check them against the files in `data/dashboard/`.
5. In Looker Studio, add BigQuery as a source and pick `houston.turnarounds` and `houston.flights`.

Suggested page: late departures by hour with one line per airport, the ground-time chart from `04_recovery.sql`, the airline scorecard, and filters for airport and airline.
