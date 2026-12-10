"""Download monthly OGDC history. Install dependency: python -m pip install beautifulsoup4"""

import argparse
import csv
import sys
import time
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

URL = "https://dps.psx.com.pk/historical"
FIELDS = ("Date", "Symbol", "Open", "High", "Low", "Close", "Volume")
OUTPUT = Path(__file__).resolve().with_name("OGDC_2021_2025.csv")


PROJECT_SYMBOLS = ("OGDC", "HBL", "MCB", "PPL", "PSO", "HUBC", "LUCK", "DGKC", "FFC", "SYS", "UBL")


def parse_date(text):
    for pattern in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d", "%d-%b-%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date: {text!r}")


def parse_month(html, year, month, symbol="OGDC"):
    soup = BeautifulSoup(html, "html.parser")
    required = ("date", "open", "high", "low", "close", "volume")
    for table in soup.find_all("table"):
        headers = [cell.get_text(strip=True).lower() for cell in table.select("tr th")]
        if not all(name in headers for name in required):
            continue
        indices = [headers.index(name) for name in required]
        rows = {}
        for tr in table.select("tr"):
            cells = tr.find_all("td", recursive=False)
            if not cells:
                continue
            if len(cells) <= max(indices):
                raise ValueError("Incomplete daily row or no data returned")
            date_text, *numbers = [cells[i].get_text(strip=True) for i in indices]
            day = parse_date(date_text)
            if (day.year, day.month) != (year, month) or day in rows:
                raise ValueError(f"Unexpected or duplicate trading date: {day}")
            values = [Decimal(value.replace(",", "")) for value in numbers]
            if any(not value.is_finite() or value < 0 for value in values):
                raise ValueError(f"Invalid numeric value on {day}")
            volume = values[-1]
            if volume != volume.to_integral_value():
                raise ValueError(f"Non-integer share volume on {day}")
            rows[day] = (day.isoformat(), symbol, *values[:-1], int(volume))
        if rows:
            return [rows[day] for day in sorted(rows)]
    raise ValueError("PSX returned no matching daily price table")


def fetch_month(year, month, symbol="OGDC"):
    form = urlencode({"symbol": symbol, "month": month, "year": year}).encode()
    request = Request(URL, data=form, headers={"Referer": URL,
                      "X-Requested-With": "XMLHttpRequest", "User-Agent": "CS4135-OGDC-collector/1.0"})
    with urlopen(request, timeout=45) as response:
        return parse_month(response.read(), year, month, symbol)


def import_manual(folder, symbols):
    """Read tab-separated or CSV copies of PSX monthly symbol tables."""
    expected = {(s, y, m) for s in symbols for y in range(2021, 2026) for m in range(1, 13)}
    seen = set()
    rows = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in {".tsv", ".csv"}:
            continue
        symbol, year, month = path.stem.upper().split("_")
        key = symbol, int(year), int(month)
        if key not in expected or key in seen:
            raise ValueError(f"Unexpected or repeated stock-month: {path.name}")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t" if path.suffix.lower() == ".tsv" else ",")
            reader.fieldnames = [h.strip().lower() for h in reader.fieldnames or []]
            columns = ("date", "open", "high", "low", "close", "volume")
            if not set(columns).issubset(reader.fieldnames):
                raise ValueError(f"{path.name}: missing headers; expected {', '.join(columns)}")
            days = set()
            for row in reader:
                day = parse_date(row["date"].strip())
                if (day.year, day.month) != key[1:] or day in days:
                    raise ValueError(f"{path.name}: unexpected or duplicate date {day}")
                if "symbol" in row and row["symbol"].strip().upper() != symbol:
                    raise ValueError(f"{path.name}: symbol mismatch at {day}")
                values = [Decimal(row[c].strip().replace(",", "")) for c in columns[1:]]
                if any(not v.is_finite() or v < 0 for v in values) or values[-1] != int(values[-1]):
                    raise ValueError(f"{path.name}: invalid price or volume at {day}")
                days.add(day)
                rows.append((day.isoformat(), symbol, *values[:-1], int(values[-1])))
            if not days:
                raise ValueError(f"{path.name}: empty table")
        seen.add(key)
    missing = sorted(expected - seen)
    print(f"Read {len(rows)} rows across {len(seen)} of {len(expected)} stock-months.")
    if missing:
        symbol, year, month = missing[0]
        raise ValueError(f"{len(missing)} stock-months still missing, including {symbol}_{year}_{month:02d}")
    return sorted(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="store_true", help="Collect all 11 project stocks")
    parser.add_argument("--manual-dir", type=Path, help="Import SYMBOL_YYYY_MM.tsv or .csv files offline")
    args = parser.parse_args()
    symbols = PROJECT_SYMBOLS if args.project else ("OGDC",)
    output = OUTPUT.with_name("PSX_11_stocks_2021_2025.csv") if args.project else OUTPUT
    if args.manual_dir:
        try:
            rows = import_manual(args.manual_dir, symbols)
        except (ValueError, OSError, InvalidOperation) as error:
            sys.exit(str(error))
    else:
        rows = download(symbols)
    save_csv(output, rows)


def download(symbols):
    rows = []
    for symbol in symbols:
        for year in range(2021, 2026):
            for month in range(1, 13):
                if rows:
                    time.sleep(2)
                try:
                    monthly = fetch_month(year, month, symbol)
                except (OSError, ValueError, InvalidOperation) as error:
                    sys.exit(f"Stopped at {symbol} {year}-{month:02d}: {error}. Final CSV was not updated.")
                rows.extend(monthly)
                print(f"{symbol} {year}-{month:02d}: {len(monthly)} trading days", flush=True)

    return rows


def save_csv(output, rows):
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=output.parent,
                            suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            writer = csv.writer(handle)
            writer.writerow(FIELDS)
            writer.writerows(rows)
        finally:
            handle.close()
            if sys.exc_info()[0] is not None:
                temporary.unlink(missing_ok=True)
    try:
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Saved {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
