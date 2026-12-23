INSERT INTO exchange_rates (
	fetched_at,
	base,
	target,
	rate)
SELECT 
	fetched_at,
	base,
	target,
	rate
FROM rates_raw;

SELECT * FROM exchange_rates;

