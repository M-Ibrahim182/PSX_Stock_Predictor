# PSX daily data

The [original Yahoo Finance snapshot](raw/PSX_yahoo_2021_2025.csv) contains unadjusted daily prices and volume for January 2021 through December 2025. The original download used yfinance. The [collector](../src/data_collection.py) requests the same daily fields and saves a separate file. Vendor revisions may change historical observations.

The [cleaning notebook](../notebooks/01_data_cleaning.ipynb) writes [clean observations](processed/psx_clean.csv) and a [row-level audit log](processed/cleaning_log.csv). SourceRow counts the header as line 1. Fields ending in Pct are percentages. RelativeVolume20 divides volume by its mean over the preceding 20 sessions.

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


## Interpretation and open checks

No manual PSX comparison files were available at review time. A zero-volume observation is excluded because traded activity cannot be confirmed from that row. Its cause is unresolved. Inconsistent prices were excluded without estimating replacements. Active dates in the ten-stock panel approximate exchange sessions. A date absent for every stock can be missed by this method. Use official session and corporate-action records to investigate unusual returns before building labels or training a model. Examples include LUCK on 3 March 2025 and SYS on 14 April 2025, each with a reported increase of about 396%.

Development-period charts use dates before 2 January 2025. The volume comparison pairs adjacent observed panel sessions and requires the outcome date to fall inside the same development period. Higher closes followed 49.55% of high-volume observations and 49.65% of typical-volume observations. The difference is descriptive and does not measure out-of-sample performance.

## Verification

A live reconstruction returned the same 12,861 stock/date keys and identical numeric OHLCV values as the original snapshot. HUBC.KA returned HTTP 404. Both notebooks were executed with installed Jupyter kernels. Checks covered row reconciliation, retained price and volume integrity, eight independently calculated example features, two embedded Matplotlib figures and a rendered Plotly figure with interactive stock traces. The original CSV hash matched before and after verification.
