-- Follow each aircraft through Houston: which flight brought it in, how late, and
-- how long the schedule left before its next departure (BigQuery)
WITH ordered AS (
  SELECT
    *,
    LAG(dest) OVER aircraft AS prev_dest,
    LAG(flight_date) OVER aircraft AS prev_date,
    LAG(sched_arr) OVER aircraft AS prev_sched_arr,
    LAG(arr_delay) OVER aircraft AS inbound_delay,
    LAG(cancelled OR diverted) OVER aircraft AS prev_disrupted
  FROM houston.flights
  WHERE tail_number IS NOT NULL
  WINDOW aircraft AS (PARTITION BY tail_number ORDER BY flight_date, sched_dep, sched_arr, flight_number)
)
SELECT
  flight_date, airline, origin AS airport, DIV(sched_dep, 60) AS dep_hour,
  inbound_delay,
  sched_dep - prev_sched_arr AS ground_time,
  dep_delay,
  dep_delay >= 15 AS left_late
FROM ordered
WHERE origin IN ('IAH', 'HOU')
  AND prev_dest = origin
  AND prev_date = flight_date
  AND NOT cancelled
  AND NOT prev_disrupted
  AND inbound_delay IS NOT NULL
  AND dep_delay IS NOT NULL
  AND sched_dep - prev_sched_arr BETWEEN 20 AND 240
