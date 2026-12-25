#Write a python scripts that fethes the naira exchange rate from an open source API
#import all modules that will be used in this script
import requests
import csv
import logging
import pyodbc
from datetime import datetime
from pathlib import Path

#Variables used in the script
API_ENDPOINT = 'https://open.er-api.com/v6/latest/USD'
CSV_FILE = Path('exchange_rates.csv')
TARGETS = ['NGN', 'EUR']  # add more currency codes here later

# connection details for SQL Server (Windows login, so no password in the code)
CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=NairaRates;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

#Log the program run with the start time and the end time of the program execution into a text file.
logging.basicConfig(
    filename='pipeline.log',
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)

#Fetch data from the API endpoint
def fetch_exchange_rates():
    response = requests.get(API_ENDPOINT, timeout=10)
    response.raise_for_status()  # Raise an error for bad responses
    json_data = response.json()
    #Keep only the currencies we want
    return {code: json_data['rates'][code] for code in TARGETS}

#Store the data in a file for future use.
def save_rates(rates, fetched_at):
    new_file = not CSV_FILE.exists()
    with open(CSV_FILE, 'a', newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(['fetched_at', 'base', 'target', 'rate'])
        for code, rate in rates.items():
            writer.writerow([fetched_at.isoformat(timespec='seconds'), 'USD', code, rate])

#Save the rates straight into SQL Server (one row per currency)
def save_to_sql(rates, fetched_at):
    with pyodbc.connect(CONN_STR) as conn:
        cursor = conn.cursor()
        for code, rate in rates.items():
            cursor.execute(
                "INSERT INTO exchange_rates (fetched_at, base, target, rate) VALUES (?, ?, ?, ?)",
                fetched_at, 'USD', code, rate
            )
        conn.commit()

#Call all your functions here:
def main():
    logging.info("Run Started")
    try:
        rates = fetch_exchange_rates()
        fetched_at = datetime.now()
        save_rates(rates, fetched_at)
        save_to_sql(rates, fetched_at)
        logging.info("Saved rates %s", rates)
        for code, rate in rates.items():
            print(f"1 USD = {rate} {code}")
    except Exception:
        logging.exception("Run Failed.")
        raise
    else:
        logging.info("Run Finished")


if __name__ == "__main__":
    main()