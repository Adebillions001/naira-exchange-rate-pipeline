--Latest rate
SELECT TOP 1 *
FROM exchange_rates
ORDER BY fetched_at DESC; 

--Average Rate
SELECT AVG(rate) AS avg_rate 
FROM exchange_rates;

--Highest and lowest rates
SELECT MAX(rate) AS highest, MIN(rate) AS lowest FROM exchange_rates;