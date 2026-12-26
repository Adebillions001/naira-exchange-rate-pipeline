# Exchange Rate Pipeline

A small data pipeline that collects the daily USD to NGN and USD to EUR
exchange rates and stores them for analysis.

## What it does
1. Fetches the latest rates from the open.er-api.com API
2. Skips any currency already saved for the day (no duplicates)
3. Saves new rates to SQL Server and to a CSV backup
4. Logs every run to `pipeline.log`
5. Runs daily through Windows Task Scheduler

## Stack
Python (requests, pyodbc), SQL Server, Windows Task Scheduler, Git/GitHub

## Project structure
- `Project_Codes/fetch_rate.py`: the pipeline script
- `Project_Codes/run_pipeline.bat`: runs the script (used by the scheduler)
- `sql/01_setup.sql`: database, tables and currency data
- `sql/02_analysis.sql`: joins, UNION and analysis queries

## Run it
pip install requests pyodbc
python Project_Codes/fetch_rate.py

## Roadmap
- [x] Fetch rates and save to CSV
- [x] Load into SQL Server
- [x] Daily scheduling
- [x] Multiple currencies
- [x] Duplicate prevention
- [ ] Window-function analysis (daily change)
- [ ] Data validation and tests
- [ ] Docker and Airflow
- [ ] Dashboard