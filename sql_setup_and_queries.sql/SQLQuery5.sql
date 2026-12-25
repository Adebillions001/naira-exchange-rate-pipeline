SELECT 
	e.fetched_at,
	b.name AS base_currency,
	c.name AS target_currency,
	c.country,
	e.rate
FROM exchange_rates e
JOIN currencies c
	ON e.target = c.code
JOIN currencies as b
	ON e.base = b.code
ORDER BY e.fetched_at DESC;


