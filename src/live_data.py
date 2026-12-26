"""Fetch daily Karachi bars and reproduce the feature calculations from the cleaning notebook."""
from datetime import datetime, timedelta, timezone
import json
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

from src.predictor import FEATURES

PKT = timezone(timedelta(hours=5))
FIELDS = ["Open", "High", "Low", "Close", "Volume"]


def fetch(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.KA?range=6mo&interval=1d"
    request = Request(url, headers={"User-Agent": "PSX-Stock-Predictor/1.0 (historical data analysis)"})
    with urlopen(request, timeout=18) as response:
        chart = json.load(response)["chart"]
    if chart.get("error") or not chart.get("result"):
        raise ValueError("Yahoo Finance returned no daily prices.")
    checked = datetime.now(PKT)
    return prepare(chart["result"][0], symbol, checked), checked


def indicators(frame):
    stock = frame.copy()
    close = stock.Close
    previous = close.shift()
    for days in (1, 5, 20):
        stock[f"Return{days}Pct"] = 100 * (close / close.shift(days) - 1)
    stock["GapPct"] = 100 * (stock.Open / previous - 1)
    stock["RangePct"] = 100 * (stock.High - stock.Low) / previous
    stock["OpenClosePct"] = 100 * (close / stock.Open - 1)
    stock["Volatility10Pct"] = stock.Return1Pct.rolling(10).std()
    stock["RelativeVolume20"] = stock.Volume / stock.Volume.shift().rolling(20).mean()
    return stock


def prepare(result, symbol, now):
    meta = result["meta"]
    if (meta["symbol"].upper(), meta["currency"], meta["exchangeTimezoneName"]) != (
            symbol + ".KA", "PKR", "Asia/Karachi"):
        raise ValueError("Unexpected stock, currency or exchange.")
    quote = result["indicators"]["quote"][0]
    frame = pd.DataFrame({key: quote[key.lower()] for key in FIELDS}, dtype=float)
    frame["Date"] = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert(
        PKT).tz_localize(None).normalize()
    # Wait until 17:00 Karachi time and respect a later provider session end.
    today = pd.Timestamp(now.date())
    end = meta.get("currentTradingPeriod", {}).get("regular", {}).get("end", 0)
    cutoff = now.replace(hour=17, minute=0, second=0, microsecond=0)
    include_today = now >= cutoff and now.timestamp() >= end
    frame = frame[(frame.Date < today) | ((frame.Date == today) & include_today)]
    frame = frame.sort_values("Date").reset_index(drop=True)
    if frame.Date.duplicated().any():
        raise ValueError("Duplicate daily quotes. Try again later.")
    # Empty rows can mark exchange holidays. Partial or zero-volume quotes break the run.
    frame = frame.dropna(subset=FIELDS, how="all").reset_index(drop=True)
    valid = (np.isfinite(frame[FIELDS]).all(axis=1) & (frame[FIELDS] > 0).all(axis=1)
             & (frame.High >= frame[["Open", "Close"]].max(axis=1))
             & (frame.Low <= frame[["Open", "Close"]].min(axis=1)))
    if frame.empty or not valid.iloc[-1]:
        raise ValueError("No complete latest quote with positive volume.")
    if (today - frame.Date.iloc[-1]).days > 5:
        raise ValueError(f"Latest close is stale ({frame.Date.iloc[-1]:%d %b %Y}).")
    frame["Symbol"] = symbol
    frame.loc[~valid, FIELDS] = np.nan
    frame = indicators(frame)
    if not np.isfinite(frame[FEATURES].iloc[-1]).all():
        raise ValueError("Need 21 complete trading sessions to calculate all inputs.")
    return frame.loc[valid].copy()
