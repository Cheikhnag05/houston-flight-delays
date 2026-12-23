-- One row per airline and Houston airport (BigQuery)
-- A cancelled or diverted flight counts as not on time.
SELECT
  airline,
  origin AS airport,
  COUNT(*) AS flights,
  ROUND(100 * COUNTIF(NOT cancelled AND NOT diverted AND arr_delay < 15) / COUNT(*), 1) AS on_time_arrival_pct,
  ROUND(100 * COUNTIF(cancelled) / COUNT(*), 2) AS cancelled_pct,
  ROUND(AVG(dep_delay), 1) AS avg_departure_delay_min
FROM houston.flights
WHERE origin IN ('IAH', 'HOU')
GROUP BY airline, airport
HAVING flights >= 1000
ORDER BY on_time_arrival_pct
