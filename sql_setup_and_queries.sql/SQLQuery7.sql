--Shows the average value of each target currencies(name)

SELECT c.name, AVG(e.rate) AS avg_rate
FROM exchange_rates e
JOIN currencies c ON e.target = c.code
GROUP BY c.name;