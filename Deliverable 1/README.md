# PSX Stock Predictor — Deliverable 1

Group 7 studies next-session price direction for ten Pakistan Stock Exchange stocks. This deliverable covers collection, cleaning and exploratory analysis for January 2021 through December 2025.

## Files and run order

1. **PSX_yahoo_2021_2025.csv** is the original Yahoo Finance snapshot. Keep this file as the input to the notebooks. Its SHA-256 is `3f4a7e10bd354fb5761051c96bd72256654d9eae6be1727bd77087fa02f0e503`.
2. **collect_yahoo.py** recollects the daily Yahoo price and volume series with Python 3.10+ and the standard library. Run `python collect_yahoo.py` from the Deliverable 1 folder if a fresh comparison is needed. It writes **PSX_yahoo_2021_2025_recollected.csv**. The original collection used yfinance. This script reconstructs the data request against Yahoo's chart service using the ten successful Karachi tickers and the originally attempted HUBC.KA. It asks for daily, unadjusted-close quote fields, uses local Karachi dates and omits incomplete bars. Vendors may later revise history.
3. Run **01_data_cleaning.ipynb** from top to bottom in the Deliverable 1 folder. It writes **psx_clean.csv** and **cleaning_log.csv**. SourceRow in the log is the original CSV line number, counting the header as line 1. Clean data contains the original seven fields, eight derived features and one return-outlier flag. Feature names ending in Pct are percentages. RelativeVolume20 is a ratio.
4. Run **02_eda.ipynb** from the same directory. It reads the clean CSV. Run the notebooks locally to display their outputs. Rerunning them uses pandas, NumPy, Matplotlib, IPython and a Python Jupyter kernel. For the interactive price chart, open the notebook in a viewer with the Plotly MIME renderer, such as VS Code with Jupyter Notebook Renderers. The Plotly figure data is embedded in the notebook.

## Audit and scope

| Check | Result |
|---|---:|
| Original stock-days across 10 stocks | 12,861 |
| Blank fields / duplicate stock-date keys | 0 / 0 |
| Excluded zero-volume records | 612 |
| Excluded inconsistent price ranges | 10 |
| Retained active stock-days | 12,239 |
| Retained rows with all eight derived inputs | 11,423 |
| Retained rows with insufficient consecutive history for some inputs | 816 |
| One-session returns flagged by the stock-specific IQR rule | 914 |

There was no overlap between the two exclusion groups. All ten stocks retain observations in all 60 months. UBL's extra record on 1 May 2025 has zero volume and is among the 612 exclusions. The log records exclusions, insufficient-history flags and IQR flags separately; a retained row can appear for more than one reason.

The raw file has five numeric measurements (open, high, low, close and volume) plus date and symbol. The row requirement of 2,500 is met before and after cleaning. Group 7's proposal defines eight derived features, and the clean file contains all eight. If the course requires eight independently collected features, the raw file is three measurements short. Confirm the instructor's interpretation.

## Interpretation and open checks

No manual PSX comparison files were available at review time. A zero-volume observation is excluded because traded activity cannot be confirmed from that row. Its cause is unresolved. Inconsistent prices were excluded without estimating replacements. Active dates in the ten-stock panel approximate exchange sessions. A date absent for every stock can be missed by this method. Use official session and corporate-action records to investigate unusual returns before building labels or training a model. Examples include LUCK on 3 March 2025 and SYS on 14 April 2025, each with a reported increase of about 396%.

Development-period charts use dates before 2 January 2025. The volume comparison pairs adjacent observed panel sessions and requires the outcome date to fall inside the same development period. Higher closes followed 49.55% of high-volume observations and 49.65% of typical-volume observations. The difference is descriptive and does not measure out-of-sample performance.

## Verification

A live reconstruction returned the same 12,861 stock/date keys and identical numeric OHLCV values as the original snapshot. HUBC.KA returned HTTP 404. Both notebooks were executed with installed Jupyter kernels. Checks covered row reconciliation, retained price and volume integrity, eight independently calculated example features, two embedded Matplotlib figures and a rendered Plotly figure with interactive stock traces. The original CSV hash matched before and after verification.

