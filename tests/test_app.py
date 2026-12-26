import unittest
from datetime import datetime, date
from unittest.mock import patch
from pathlib import Path

import numpy as np
import joblib
from src.predictor import WEEKLY, split, with_horizon
from streamlit.testing.v1 import AppTest

from src.predictor import CUTOFF, FEATURES, evaluate, load_project, metrics, predict
from src.live_data import indicators, PKT, prepare, FIELDS


class PredictorTests(unittest.TestCase):
    def test_cloud_entrypoint(self):
        entry = Path(__file__).resolve().parents[1] / "Deliverable 3" / "app.py"
        app = AppTest.from_file(str(entry), default_timeout=90).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(app.metric[4].value, "52.20%")
        app.radio[0].set_value("Weekly · 5 sessions").run()
        self.assertEqual(app.metric[4].value, "50.25%")

    @classmethod
    def setUpClass(cls):
        cls.prices, cls.model, _ = load_project()
        cls.test = evaluate(cls.prices, cls.model)

    def test_notebook_results(self):
        self.assertEqual(len(self.test), 2245)
        accuracy, balanced, baseline, matrix = metrics(self.test)
        self.assertAlmostEqual(accuracy, .522, places=4)
        self.assertAlmostEqual(balanced, .5188, places=4)
        self.assertAlmostEqual(baseline, .4988, places=4)
        self.assertEqual(matrix.tolist(), [[786, 358], [715, 386]])

    def test_weekly(self):
        weekly = with_horizon(self.prices, 5)
        train, test = split(weekly)
        self.assertLess(train.NextDate.max(), test.Date.min())
        self.assertEqual((len(train), len(test)), (9007, 2169))
        dates = weekly.set_index("Date").Session.to_dict()
        self.assertTrue((test.NextDate.map(dates) - test.Session == 5).all())
        model = joblib.load(WEEKLY)
        self.assertEqual(model.get_params(), self.model.get_params())
        scored = evaluate(weekly, model)
        self.assertEqual(metrics(scored)[3].tolist(), [[461, 507], [572, 629]])
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=90).run()
        app.radio[0].set_value("Weekly · 5 sessions").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[4].value, "50.25%")
        row = test[test.Symbol == "HBL"].iloc[-1]
        self.assertEqual(app.date_input[0].value, row.NextDate.date())
        self.assertEqual(app.metric[0].value, f"{row.Close:,.2f}")

    def test_each_stock(self):
        eligible = self.prices[self.prices.Ready & (self.prices.Date >= CUTOFF)]
        self.assertEqual(eligible.Symbol.nunique(), 10)
        for _, stock in eligible.groupby("Symbol"):
            row = stock.tail(1)
            label, score = predict(self.model, row)
            self.assertEqual(label, int(score >= .5))
            self.assertTrue(0 <= score <= 1)
            # Future prices must never affect inference.
            self.assertEqual(predict(self.model, row.assign(NextClose=1e8)), (label, score))

    def test_bad_inputs(self):
        for value in [np.nan, np.inf]:
            row = self.test.head(1).copy()
            row[FEATURES[0]] = value
            with self.assertRaises(ValueError):
                predict(self.model, row)
        with self.assertRaises(ValueError):
            predict(self.model, self.test.head(0))

    def test_feature_parity(self):
        for _, stock in self.prices.groupby("Symbol"):
            actual = indicators(stock)
            np.testing.assert_allclose(actual.loc[stock.Ready, FEATURES],
                                       stock.loc[stock.Ready, FEATURES], atol=1e-6)

    def test_live(self):
        stock = self.prices[self.prices.Symbol == "HBL"].tail(40)
        quote = {k.lower(): stock[k].tolist() for k in FIELDS}
        data = {"meta": {"symbol": "HBL.KA", "currency": "PKR", "exchangeTimezoneName": "Asia/Karachi"},
                "timestamp": [d.tz_localize(PKT).timestamp() for d in stock.Date],
                "indicators": {"quote": [quote]}}
        now = datetime(2025, 12, 31, 14, tzinfo=PKT)
        live = prepare(data, "HBL", now)
        self.assertEqual(live.Date.iloc[-1], stock.Date.iloc[-2])
        with self.assertRaises(ValueError):
            prepare(data, "HBL", datetime(2026, 1, 15, tzinfo=PKT))
        with patch("src.live_data.fetch", return_value=(live, now)):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=90).run()
            app.radio[1].set_value("Live prediction").run()
            self.assertFalse(app.exception)
            self.assertIn("30 Dec 2025", app.info[0].value)
            self.assertEqual(app.metric[0].value, f"{stock.Close.iloc[-2]:,.2f}")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            app.radio[0].set_value("Weekly · 5 sessions").run()
            self.assertFalse(app.exception)
            self.assertIn("fifth trading session", app.info[0].value)
            self.assertEqual(app.metric[4].value, "50.25%")

    def test_widgets(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(len(app.tabs), 4)
        app.selectbox[0].select("PPL").run()
        self.assertFalse(app.exception)
        earlier = self.prices[(self.prices.Symbol == "PPL") & self.prices.Ready].Date.iloc[-6]
        app.date_input[0].set_value(earlier.date()).run()
        self.assertFalse(app.exception)
        self.assertIn("PPL", app.subheader[0].value)
        selected = (self.prices.Symbol == "PPL") & (self.prices.NextDate == earlier)
        close = self.prices.loc[selected, "Close"].item()
        self.assertEqual(app.metric[0].value, f"{close:,.2f}")
        app.date_input[0].set_value(date(2025, 12, 21)).run()
        self.assertIn("No eligible", app.warning[0].value)
        app.date_input[0].set_value(date(2024, 12, 30)).run()
        self.assertIn("trained", app.warning[0].value)


if __name__ == "__main__":
    unittest.main()
