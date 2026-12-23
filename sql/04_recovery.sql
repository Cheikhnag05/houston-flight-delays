-- When the aircraft lands 30 to 59 minutes late, does scheduled ground time absorb it? (BigQuery)
-- `turnarounds` is the result of 03_turnarounds.sql, saved as a view.
SELECT
  CASE
    WHEN ground_time < 45 THEN '1: under 45 min'
    WHEN ground_time < 60 THEN '2: 45-59 min'
    WHEN ground_time < 75 THEN '3: 60-74 min'
    WHEN ground_time < 90 THEN '4: 75-89 min'
    ELSE '5: 90 min and over'
  END AS scheduled_ground_time,
  COUNT(*) AS turnarounds,
  ROUND(AVG(inbound_delay), 1) AS avg_inbound_delay_min,
  ROUND(100 * COUNTIF(left_late) / COUNT(*), 1) AS left_late_pct
FROM houston.turnarounds
WHERE inbound_delay BETWEEN 30 AND 59
GROUP BY scheduled_ground_time
ORDER BY scheduled_ground_time
