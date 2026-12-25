SELECT fetched_at, rate, 'Morning run' AS run_type
FROM exchange_rates
WHERE CAST(fetched_at AS TIME) < '12:00:00'

UNION 

SELECT fetched_at, rate, 'Afternoon run' AS run_type
FROM exchange_rates
WHERE CAST(fetched_at AS TIME) >= '12:00:00';