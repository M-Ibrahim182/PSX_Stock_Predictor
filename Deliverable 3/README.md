# PSX Stock Predictor · Group 7

The app reads the existing repository files directly. Keep the three deliverable folders together.
Live prediction requires internet access to Yahoo Finance. Historical prediction works offline.
Both modes use the saved classifier for the selected horizon without retraining or API keys.

## Daily and weekly forecasts

Daily predicts the next close. Weekly predicts whether the fifth trading session closes above the starting close. In historical mode choose the outcome date. Inputs come from one or five sessions earlier. Live forecasts start at the latest available completed close.

The weekly model uses the daily classifier's settings and the same eight indicators. The training script clones the estimator without fitted trees and fits it on 9,007 complete five-session examples with outcomes before 2 January 2025. Windows crossing the cutoff or missing an intermediate panel session are excluded. Overlapping windows mean the weekly observations are correlated.

| Horizon | 2025 examples | Accuracy | Balanced accuracy | Majority baseline balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| Daily | 2,245 | 52.20% | 51.88% | 49.88% |
| Weekly | 2,169 | 50.25% | 50.00% | 50.32% |

To rebuild only the weekly artifact from the repository root, run
` .\.venv\Scripts\python.exe "Deliverable 3/train_weekly.py" `.
This replaces `Deliverable 3/weekly_psx_model.joblib`. The original daily file is read only.

## Run locally

From the repository root in PowerShell, use Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run "Deliverable 3/app.py"
```

Open http://localhost:8501. Press Ctrl+C in the terminal to stop the server.
On macOS or Linux, use `.venv/bin/python` in place of the Windows interpreter path.

## Demo

1. In **Predictor**, choose a ticker and mode. **Historical prediction** takes the date to predict from the 2021–2025 calendar. It uses the preceding session and compares the prediction with the chosen day's close. Earlier training dates are flagged. **Live prediction** fetches six months of daily bars for the selected .KA ticker and predicts the session after the latest available close. Check the displayed quote date.
2. Switch the chart period to inspect prior prices and volume. Expand the input table to explain the eight indicators. The chart and download end on the selected date.
3. Use **Market** to compare returns and trading activity on a single date across the panel.
4. Use **Model results** to explain the test metrics, errors and validation comparison. **About** describes the source and limitations.

A rise means the following session closes strictly higher. A tie counts as flat or lower. Historical evaluation excludes gaps in the panel. Scores are uncalibrated and should not guide trades.

Live mode refreshes every 15 minutes while the page is open. Refresh prices bypasses the selected stock's cache. Today's quote is excluded until 17:00 PKT and the provider's regular close. Quotes older than five calendar days are rejected. The feed may lag, and a single listing cannot distinguish missing dates from exchange holidays. Empty rows are skipped. Invalid or zero-volume observations within the last 21 bars prevent inference. The historical Market tab and model evaluation remain unchanged.

## Deploy

Include these files in the GitHub branch used for hosting.

- `Deliverable 1/psx_clean.csv`
- `Deliverable 2/best_psx_model.joblib`
- `Deliverable 2/model_comparison.csv`
- The entire `Deliverable 3` folder, root `requirements.txt` and `.streamlit/config.toml`

Keep the requirements file at the repository root. The cloud installer split the space in the nested folder name when processing dependencies.

Use only the trusted model produced by the project notebook. Joblib files can execute code when loaded.
For Streamlit Community Cloud select the repository and branch, use `Deliverable 3/app.py` as the entry point and choose Python 3.12. Check the deployed URL in a signed-out window before submitting.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s "Deliverable 3" -v
```

Tests check the notebook's 2,245 test pairs and confusion matrix, prediction inputs, all ten symbols and Streamlit widget changes.
