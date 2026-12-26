"""Download daily prices and volume for the historical PSX dataset.

The original CSV was collected with yfinance. This script reads the same
daily quote fields directly from Yahoo Finance using Python's standard library.
"""
import csv
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError
from urllib.request import Request, urlopen

STOCKS = ["OGDC", "HBL", "MCB", "PPL", "PSO", "HUBC", "LUCK", "DGKC", "FFC", "SYS", "UBL"]
COLUMNS = ["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"]
KARACHI = timezone(timedelta(hours=5))
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "PSX_yahoo_2021_2025_recollected.csv"


def download_stock(symbol):
    # Yahoo uses .KA for the Karachi listing and timestamps for the date range.
    # The end date is excluded, so 1 Jan 2026 includes all of December 2025.
    ticker = symbol + ".KA"
    start = int(datetime(2021, 1, 1, tzinfo=KARACHI).timestamp())
    end = int(datetime(2026, 1, 1, tzinfo=KARACHI).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    url += f"?period1={start}&period2={end}&interval=1d"

    # Ask Yahoo for one stock and read its reply as a Python dictionary.
    request = Request(url, headers={"User-Agent": "PSX-Stock-Predictor/1.0 (historical data analysis)"})
    try:
        with urlopen(request, timeout=30) as response:
            chart = json.load(response)["chart"]
    except HTTPError as error:
        if error.code == 404:
            print(f"{ticker}: Yahoo could not find this ticker")
            return []
        raise

    if chart["error"] or not chart["result"]:
        raise ValueError(f"{ticker}: Yahoo returned an error or an empty chart")

    stock = chart["result"][0]
    info = stock["meta"]
    # Similar symbols exist on other exchanges. Check the listing before using its prices.
    if info["symbol"].upper() != ticker or info["currency"] != "PKR" or info["exchangeTimezoneName"] != "Asia/Karachi":
        raise ValueError(f"{ticker}: unexpected listing or currency")

    # Yahoo sends a separate list for each column. zip pairs values for the same day.
    quote = stock["indicators"]["quote"][0]
    daily_values = zip(stock["timestamp"], quote["open"], quote["high"], quote["low"],
                       quote["close"], quote["volume"], strict=True)
    rows = []
    seen_dates = set()
    for timestamp, opening, high, low, close, volume in daily_values:
        if None in (opening, high, low, close, volume):
            continue  # A missing measurement is different from a reported zero.
        day = datetime.fromtimestamp(timestamp, KARACHI).date().isoformat()
        if day in seen_dates or not "2021-01-01" <= day <= "2025-12-31":
            raise ValueError(f"{ticker}: repeated or out-of-range date {day}")
        seen_dates.add(day)
        rows.append([day, symbol, opening, high, low, close, volume])
    return rows


def collect(output=OUTPUT):
    rows = []
    for symbol in STOCKS:
        time.sleep(1)  # Space out requests to Yahoo.
        stock_rows = download_stock(symbol)
        print(f"{symbol}: {len(stock_rows)} rows")
        rows.extend(stock_rows)

    if not rows:
        raise ValueError("Yahoo returned no usable rows")
    rows.sort()  # Date is the first column and symbol is the second.

    # Write a separate CSV. Replace the previous download only after writing every row.
    with NamedTemporaryFile("w", dir=output.parent, delete=False, newline="", encoding="utf-8") as file:
        temporary = Path(file.name)
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    temporary.replace(output)
    print(f"Saved {len(rows)} rows to {output}")


if __name__ == "__main__":
    collect()
