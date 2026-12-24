#Write a python scripts that fethes the naira exchange rate from an open source API
#import all modules that will be used in this script
import requests
import csv
import logging
import pyodbc  # NEW
from datetime import datetime
from pathlib import Path

#Variables used in the script
API_ENDPOINT = 'https://open.er-api.com/v6/latest/USD'
CSV_FILE = Path('exchange_rates.csv')

# NEW: connection details for SQL Server (Windows login, so no password in the code)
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

#Make the code run daily and retrieve the latest data from the API endpoint.
#Fetch data from the API endpoint
def fetch_exchange_rate():
    response = requests.get(API_ENDPOINT, timeout=10)
    response.raise_for_status()  # Raise an error for bad responses
    json_data = response.json()
    #Clean the data gotten from the endpoint.
    return json_data['rates']['NGN']

#Store the data in a file for future use.
def save_rate(rate):
    new_file = not CSV_FILE.exists()
    with open(CSV_FILE, 'a', newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(['fetched_at', 'base', 'target', 'rate'])
        writer.writerow([datetime.now().isoformat(timespec='seconds'), 'USD', 'NGN', rate])

# NEW: save the rate straight into SQL Server
def save_to_sql(rate):
    with pyodbc.connect(CONN_STR) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO exchange_rates (fetched_at, base, target, rate) VALUES (?, ?, ?, ?)",
            datetime.now(), 'USD', 'NGN', rate
        )
        conn.commit()

#At the end of the week, send an email to the user with the data collected and the file attached to it.

#Call all your functions here:
def main():
    logging.info("Run Started")
    try:
        rate = fetch_exchange_rate()
        save_rate(rate)
        save_to_sql(rate)  # NEW
        logging.info("Saved rate %s", rate)
        print(f"1 USD = {rate} NGN")
    except Exception:
        logging.exception("Run Failed.")
        raise
    else:
        logging.info("Run Finished")


if __name__ == "__main__":
    main()