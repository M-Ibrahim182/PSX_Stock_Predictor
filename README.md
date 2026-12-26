# PSX Stock Predictor

**CS4135 Data Science Technologies, Group 7** — Ibrahim, Azka and Abdullah

[Open the live app](https://psx-stock-predictor.streamlit.app/) · [GitHub repository](https://github.com/M-Ibrahim182/PSX_Stock_Predictor) · [Setup and tests](Deliverable%203/README.md)

The PSX Stock Predictor forecasts whether one of ten Pakistan Stock Exchange stocks will close higher or finish flat or lower. Select a daily or five-session forecast, then use the latest available close or choose a historical date to compare a prediction with the actual outcome.

## Deliverable 3 submission

- [Final project report (Word)](Deliverable%203/Group%207_PSX_Predictor_Deliverable%203%20Report.docx)
- [Presentation (PDF)](Deliverable%203/Group%207%20-%20Live%20demo.pdf) and [editable slides with presenter notes](Deliverable%203/Group%207%20-%20Live%20demo.md)
- [Streamlit frontend](Deliverable%203/app.py), [Python prediction backend](Deliverable%203/predictor.py) and [live data retrieval](Deliverable%203/live.py)

The two gradient boosting models use eight indicators calculated from daily Yahoo Finance prices and trading volume. The cleaned 2021–2025 dataset contains 12,239 observations across DGKC, FFC, HBL, LUCK, MCB, OGDC, PPL, PSO, SYS and UBL.

## Try a forecast

Select **HBL**, **Historical prediction** and **31 December 2025**. Switch between daily and weekly forecasts. The same closing price of PKR 323.41 was below the previous close and above the close five sessions earlier.

For a current forecast, choose **Live prediction** and check the displayed quote date. Yahoo Finance data can lag. A higher close is a rise. Ties count as flat or lower.

## Run the app locally

Download and extract the repository or clone it with Git. Keep all three deliverable folders together. Open PowerShell in the folder containing `requirements.txt` and run these commands with Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run "Deliverable 3/app.py"
```

Open [localhost:8501](http://localhost:8501). The saved models support offline historical forecasts. Live mode needs internet access. Press Ctrl+C to stop the server. After setup, Windows users can also launch the app with [Run app.bat](Deliverable%203/Run%20app.bat).

## 2025 test results

| Forecast | Cases | Accuracy | Balanced accuracy | Baseline balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| Next session | 2,245 | 52.20% | 51.88% | 49.88% |
| Five sessions | 2,169 | 50.25% | 50.00% | 50.32% |

The baseline predicts each stock's most common training outcome. The daily model missed 715 of 1,101 rises. The weekly model performed near chance. These uncalibrated predictions are for classroom analysis.

## Reproduce the project

The app runs with the saved models. To rerun the notebooks, install Jupyter, Matplotlib and Plotly in the same Python environment and select its kernel. Run each notebook from its own folder.

1. [Deliverable 1 — Collection, cleaning and exploration](Deliverable%201/). Run the cleaning notebook and then the EDA notebook from this folder. Cleaning creates `psx_clean.csv` and `cleaning_log.csv`. See the [data audit and instructions](Deliverable%201/README.md).
2. [Deliverable 2 — Model training and tuning](Deliverable%202/). Run the training notebook from this folder after cleaning. It reads the clean dataset from Deliverable 1 and saves `best_psx_model.joblib` in Deliverable 2.
3. [Deliverable 3 — Streamlit application](Deliverable%203/). Explore historical predictions, market data and model results. See the [setup and deployment instructions](Deliverable%203/README.md).
