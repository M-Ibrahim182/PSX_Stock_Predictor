# PSX Stock Predictor · Group 7

[Live application](https://psx-stock-predictor.streamlit.app/) · [GitHub repository](https://github.com/M-Ibrahim182/PSX_Stock_Predictor) · [Application source](https://github.com/M-Ibrahim182/PSX_Stock_Predictor/tree/main/Deliverable%203)

CS4135 Data Science Technologies. Ibrahim, Azka and Abdullah.

The app reads the existing repository files directly. Keep the three deliverable folders together.
Live prediction requires internet access to Yahoo Finance. Historical prediction works offline.
Both modes use the saved classifier for the selected horizon without retraining or API keys.

## Daily and weekly forecasts

Daily predicts whether the next trading session will close higher. Weekly makes the same comparison five sessions ahead. In historical mode choose the outcome date. Inputs come from one or five sessions earlier. Live forecasts start at the latest available completed close.

The weekly model uses the daily classifier's settings and the same eight indicators. The training script clones the estimator without fitted trees and fits it on 9,007 complete five-session examples with outcomes before 2 January 2025. Windows crossing the cutoff or missing an intermediate panel session are excluded. Overlapping windows mean the weekly observations are correlated.

| Horizon | 2025 examples | Accuracy | Balanced accuracy | Majority baseline balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| Daily | 2,245 | 52.20% | 51.88% | 49.88% |
| Weekly | 2,169 | 50.25% | 50.00% | 50.32% |

## Run locally

From the repository root in PowerShell, use Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run "Deliverable 3/app.py"
```

Open [localhost:8501](http://localhost:8501). Press Ctrl+C in the terminal to stop the server.
On macOS or Linux, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` in place of the Windows interpreter path.

## Source code

- [app.py](app.py) handles stock and date selection, forecasts and Plotly charts.
- [predictor.py](predictor.py) loads the data and models, aligns trading sessions and scores predictions.
- [live.py](live.py) retrieves Yahoo Finance quotes and calculates the eight inputs.
- [train_weekly.py](train_weekly.py) trains the weekly classifier. After setup, running `.\.venv\Scripts\python.exe "Deliverable 3/train_weekly.py"` from the repository root replaces only the weekly model.

## Demo

[Final report](Group%207_PSX_Predictor_Deliverable%203%20Report.docx) · [Presentation slides](Group%207%20-%20Live%20demo.pdf) · [Editable slides and presenter notes](Group%207%20-%20Live%20demo.md)

1. In **Predictor**, select HBL and choose 31 December 2025 in historical mode. Daily uses the 30 December close of PKR 324.19. Weekly uses the 23 December close of PKR 320.48. Both predicted a rise. The actual PKR 323.41 close makes only the weekly call correct. Switch to **Live prediction** to forecast one or five sessions from the latest available close.
2. Switch the chart period to inspect prior prices and volume. Expand the input table to explain the eight indicators. The chart and CSV end at the starting close, before the target date.
3. Use **Market** to compare returns and trading activity on a single date across the panel.
4. Use **Model results** to explain the test metrics, errors and validation comparison. **About** describes the source and limitations.

Select Sunday 21 December 2025 to demonstrate the missing-session warning, then return to a trading day. A rise means the target close exceeds the starting close. A tie counts as flat or lower. Historical evaluation excludes gaps in the panel. Scores are uncalibrated and should not guide trades.

Live mode refreshes every 15 minutes while the page is open. Refresh prices bypasses the selected stock's cache. Today's quote is excluded until 17:00 PKT and the provider's regular close. Quotes older than five calendar days are rejected. The feed may lag, and a single listing cannot distinguish missing dates from exchange holidays. Empty rows are skipped. Invalid or zero-volume observations within the last 21 bars prevent inference. The historical Market tab and model evaluation remain unchanged.

## Deploy

Include these files in the GitHub branch used for hosting.

- `Deliverable 1/psx_clean.csv`
- `Deliverable 2/best_psx_model.joblib`
- `Deliverable 2/model_comparison.csv`
- The entire `Deliverable 3` folder, root `requirements.txt` and `.streamlit/config.toml`

Keep the requirements file at the repository root. The cloud installer split the space in the nested folder name when processing dependencies.

Use only the trusted model produced by the project notebook. Joblib files can execute code when loaded.
For Streamlit Community Cloud select `M-Ibrahim182/PSX_Stock_Predictor`, branch `main`, and entry point `Deliverable 3/app.py`. The local tests used Python 3.12. The public deployment used Python 3.14. No API keys are required.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s "Deliverable 3" -v
```

The seven tests cover both models, all ten stocks, feature calculations, rejected inputs, live quote handling and Streamlit controls. The live test uses a fixed sample so it can run offline.
