# PSX Stock Predictor

[Open the live dashboard](https://psx-stock-predictor.streamlit.app/) · [Explore the data](data/README.md) · [View validation results](results/model_comparison.csv)

Estimate whether a Pakistan Stock Exchange stock will close **higher** or **flat or lower** after one or five trading sessions. The Streamlit dashboard lets you replay historical forecasts, compare them with actual closes and generate a new forecast from the latest available daily quote.

## Try it with HBL

Select **Historical prediction**, **HBL** and **31 December 2025**. Both models predicted a rise. The same closing price of PKR 323.41 produced different outcomes because each forecast started on a different date.

| Forecast | Starting close | Actual movement | Prediction |
| --- | ---: | ---: | --- |
| Daily, 30 December | PKR 324.19 | −0.24% | Incorrect |
| Weekly, 23 December | PKR 320.48 | +0.91% | Correct |

Switch to **Live prediction** to fetch six months of daily Yahoo Finance quotes. Check the displayed close date before interpreting the forecast. The app refreshes every 15 minutes while open and rejects quotes older than five calendar days. The price and volume chart ends at the forecast’s starting close.

## Run locally

Use Python 3.12 and run these commands from the repository root. The saved models and historical data are included. Only live forecasts require network access after installation.

```sh
git clone https://github.com/M-Ibrahim182/PSX_Stock_Predictor.git
cd PSX_Stock_Predictor
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on macOS and Linux. On systems where Python is named `python3`, use that command to create the environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). On Windows, [run.bat](run.bat) starts the app after installation. No API keys are required.

## Model performance

Both gradient boosting classifiers use eight indicators. The target is a strictly higher close after the selected number of trading sessions. Training outcomes end before 2 January 2025. Evaluation excludes missing sessions and windows crossing the split.

| Horizon | Training cases | 2025 test cases | Accuracy | Balanced accuracy | Baseline balanced accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| One session | 9,128 | 2,245 | 52.20% | 51.88% | 49.88% |
| Five sessions | 9,007 | 2,169 | 50.25% | 50.00% | 50.32% |

The baseline always predicts each stock’s most common training outcome. Balanced accuracy gives equal weight to rises and flat or lower closes. The daily classifier missed 715 of 1,101 rises. Weekly performance was near chance, and overlapping five-session windows share observations.

### Model selection

Five expanding validation splits compared logistic regression, random forest and gradient boosting on earlier data. Gradient boosting with all eight features had the highest mean balanced accuracy at 51.97%. The weekly model uses the same settings and a separately fitted classifier.

![Balanced accuracy across five validation rounds for three classifiers before and after tuning](results/model_comparison.png)

## Data and limitations

The [cleaned dataset](data/processed/psx_clean.csv) contains 12,239 stock-days from 2021 through 2025 for DGKC, FFC, HBL, LUCK, MCB, OGDC, PPL, PSO, SYS and UBL. The inputs are returns over one, five and twenty sessions, the opening gap, intraday range, open-to-close change, ten-session volatility and relative volume.

Daily quotes may be delayed or incomplete. Unadjusted prices can jump around corporate actions. The model estimates direction only. The probability estimates are uncalibrated and the results do not establish trading profitability.

## Reproduce the analysis

Install the optional notebook dependencies with `python -m pip install -r requirements-dev.txt`, then start `python -m jupyter lab` from the repository root. Run the notebooks in order using the same environment. Training replaces the corresponding saved model.

| Step | Code | Output |
| --- | --- | --- |
| Collect | [Yahoo Finance collector](src/data_collection.py) | A separate comparison download in [data/raw](data/raw/) |
| Clean | [01 · Data cleaning](notebooks/01_data_cleaning.ipynb) | [Feature data and audit log](data/processed/) |
| Explore | [02 · Exploratory analysis](notebooks/02_exploratory_analysis.ipynb) | Return distributions and price charts |
| Train daily | [03 · Model training](notebooks/03_model_training.ipynb) | [Daily model](models/daily_model.joblib) and [validation results](results/) |
| Train weekly | [Weekly training](src/train_weekly.py) | [Weekly model](models/weekly_model.joblib) |

Run `python -m src.train_weekly` from the repository root to fit the weekly model. To reproduce the published results, use the original snapshot. The optional `python -m src.data_collection` command saves fresh data separately because the provider can revise older quotes.

## Application and tests

[app.py](app.py) renders the dashboard. [live_data.py](src/live_data.py) validates quotes and calculates inputs. [predictor.py](src/predictor.py) loads the saved models, aligns trading sessions and evaluates forecasts. For a new Streamlit Cloud deployment, select `app.py` on `production` and keep [requirements.txt](requirements.txt) at the repository root.

Run `python -m unittest discover -s tests -v` to test both forecast horizons, feature calculations, model results, live quote validation and interface controls. The [tests](tests/test_app.py) use a fixed quote sample and run offline.

## Contributors

[Ibrahim](https://github.com/M-Ibrahim182), [Azka](https://github.com/azkabutt77) and [Abdullah](https://github.com/naeemabdullah593-ship-it).
