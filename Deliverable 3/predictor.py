"""Inference and chronological evaluation using Deliverable 2's exact split."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Deliverable 1" / "psx_clean.csv"
MODEL = ROOT / "Deliverable 2" / "best_psx_model.joblib"
WEEKLY = Path(__file__).with_name("weekly_psx_model.joblib")
SCORES = MODEL.with_name("model_comparison.csv")
FEATURES = ["Return1Pct", "Return5Pct", "Return20Pct", "GapPct", "RangePct",
            "OpenClosePct", "Volatility10Pct", "RelativeVolume20"]
CUTOFF = pd.Timestamp("2025-01-02")


def load_project():
    prices = pd.read_csv(DATA, parse_dates=["Date"]).sort_values(["Symbol", "Date"])
    if prices.empty or prices.duplicated(["Symbol", "Date"]).any():
        raise ValueError("Expected unique stock sessions.")
    prices["Date"] = pd.to_datetime(prices.Date)
    if prices[["Date", "Symbol", "Close", "Volume"]].isna().any().any():
        raise ValueError("Missing price or session.")
    model = joblib.load(MODEL)
    if list(model.feature_names_in_) != FEATURES or list(model.classes_) != [0, 1]:
        raise ValueError("Incompatible classifier.")
    prices["Ready"] = np.isfinite(prices[FEATURES]).all(axis=1)
    prices["Session"] = prices.Date.rank(method="dense")
    return with_horizon(prices, 1), model, pd.read_csv(SCORES)


def with_horizon(prices, sessions):
    frame = prices.copy()
    stocks = frame.groupby("Symbol")
    # Requiring both offsets to match rules out missing intermediate sessions.
    complete = stocks.Session.shift(-sessions) == frame.Session + sessions
    frame["NextDate"] = stocks.Date.shift(-sessions).where(complete)
    frame["NextClose"] = stocks.Close.shift(-sessions).where(complete)
    return frame


def predict(model, session):
    values = session[FEATURES]
    if len(values) != 1 or not np.isfinite(values).all().all():
        raise ValueError("Choose a session with all eight indicators.")
    return int(model.predict(values)[0]), float(model.predict_proba(values)[0, 1])


def split(prices):
    pairs = prices.loc[prices.Ready & prices.NextDate.notna()].copy()
    pairs["Target"] = (pairs.NextClose > pairs.Close).astype(int)
    train = pairs[pairs.NextDate < CUTOFF]
    test = pairs[pairs.Date >= CUTOFF].copy()
    return train, test


def evaluate(prices, model):
    train, test = split(prices)
    rates = train.groupby("Symbol").Target.mean()
    test["Baseline"] = (test.Symbol.map(rates).fillna(train.Target.mean()) > .5).astype(int)
    test["Prediction"] = model.predict(test[FEATURES])
    return test


def metrics(test):
    return (accuracy_score(test.Target, test.Prediction),
            balanced_accuracy_score(test.Target, test.Prediction),
            balanced_accuracy_score(test.Target, test.Baseline),
            confusion_matrix(test.Target, test.Prediction, labels=[0, 1]))
