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

#Save the rates into SQL Server, skipping any currency already saved today.
#Returns only the rates that were actually inserted.
def save_to_sql(rates, fetched_at):
    inserted = {}
    with pyodbc.connect(CONN_STR) as conn:
        cursor = conn.cursor()
        for code, rate in rates.items():
            cursor.execute(
                "SELECT COUNT(*) FROM exchange_rates "
                "WHERE base = ? AND target = ? AND CAST(fetched_at AS DATE) = CAST(? AS DATE)",
                'USD', code, fetched_at
            )
            already_saved = cursor.fetchone()[0] > 0
            if already_saved:
                logging.info("Skipped %s: already saved today", code)
                continue
            cursor.execute(
                "INSERT INTO exchange_rates (fetched_at, base, target, rate) VALUES (?, ?, ?, ?)",
                fetched_at, 'USD', code, rate
            )
            inserted[code] = rate
        conn.commit()
    return inserted

#Store the data in a file for future use (only rows that were new).
def save_rates(rates, fetched_at):
    new_file = not CSV_FILE.exists()
    with open(CSV_FILE, 'a', newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(['fetched_at', 'base', 'target', 'rate'])
        for code, rate in rates.items():
            writer.writerow([fetched_at.isoformat(timespec='seconds'), 'USD', code, rate])

#Call all your functions here:
def main():
    logging.info("Run Started")
    try:
        rates = fetch_exchange_rates()
        fetched_at = datetime.now()
        inserted = save_to_sql(rates, fetched_at)
        if inserted:
            save_rates(inserted, fetched_at)
            logging.info("Saved rates %s", inserted)
            for code, rate in inserted.items():
                print(f"Saved: 1 USD = {rate} {code}")
        else:
            logging.info("Nothing new to save")
            print("Nothing new: today's rates are already saved.")
    except Exception:
        logging.exception("Run Failed.")
        raise
    else:
        logging.info("Run Finished")


if __name__ == "__main__":
    main()