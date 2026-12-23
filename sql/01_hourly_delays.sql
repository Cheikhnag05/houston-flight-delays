-- Share of departures leaving 15+ minutes late, by airport and scheduled hour (BigQuery)
SELECT
  origin AS airport,
  DIV(sched_dep, 60) AS dep_hour,
  COUNT(*) AS flights,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(NOT cancelled AND dep_delay >= 15), COUNTIF(NOT cancelled)), 1) AS late_departure_pct,
  ROUND(100 * SAFE_DIVIDE(SUM(late_aircraft_delay),
        SUM(carrier_delay + weather_delay + nas_delay + security_delay + late_aircraft_delay)), 1) AS late_aircraft_share_pct
FROM houston.flights
WHERE origin IN ('IAH', 'HOU')
GROUP BY airport, dep_hour
HAVING flights >= 100
ORDER BY airport, dep_hour
