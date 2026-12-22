# Naira Exchange Rate Pipeline

Fetches the daily USD to NGN exchange rate from open.er-api.com,
saves it to a CSV, and logs each run.

## Run it
pip install requests
python fetch_rate.py

## Roadmap
- [ ] Load data into SQL Server
- [ ] Write analysis queries
- [ ] Schedule daily runs
- [ ] Docker + Airflow