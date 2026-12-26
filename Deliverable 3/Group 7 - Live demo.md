---
marp: true
theme: default
size: 16:9
style: |
  section { font-family: Arial, sans-serif; color: #162f3b; padding: 68px 80px; font-size: 31px; }
  h1 { color: #17597b; font-size: 46px; }
  h2 { color: #17597b; font-size: 36px; }
  strong, a { color: #08644e; }
  table { font-size: 27px; }
  th, td { padding: 12px 19px; }
  section.lead { background: #14394b; color: white; }
  section.lead h1 { color: white; font-size: 72px; }
  section.lead a { color: #9fe7d1; }
---

<!-- _class: lead -->

CS4135 Data Science Technologies / Group 7

# Predicting stock price direction on the PSX

Ibrahim, Azka and Abdullah

[Open the live application](https://psx-stock-predictor.streamlit.app/)

<!-- Ask whether a stock can fall over one session while rising over five. Open the app in a second tab for the HBL example. -->

---

# Will the stock close higher?

Our app predicts price direction for **10 Pakistan Stock Exchange stocks**. Users choose a stock and a forecast period of one or five trading sessions.

The model predicts **Higher** if it expects the target close to exceed the starting close. **Flat or lower** includes an unchanged price.

We collected daily quotes from Yahoo Finance for 2021–2025. After cleaning, we had **12,239 stock-days** to calculate eight indicators.

<!-- Explain that the model estimates direction, not the number of rupees gained or lost. We removed 612 zero-volume records and 10 inconsistent price records. Source https://github.com/M-Ibrahim182/PSX_Stock_Predictor/tree/main/Deliverable%201 -->

---

# Gradient boosting ranked first for daily forecasts

Mean balanced accuracy across five chronological validation rounds using the same eight indicators

| Daily classifier | Before tuning | After tuning |
| :--- | ---: | ---: |
| Logistic regression | 50.68% | 50.71% |
| Random forest | 50.96% | 50.96% |
| Gradient boosting | 51.97% | **51.97%** |

We trained a separate weekly model with the winning settings. We reserved 2025 for testing both models on unseen dates.

<!-- Explain that each validation round uses earlier dates for training. Source https://github.com/M-Ibrahim182/PSX_Stock_Predictor/blob/main/Deliverable%202/model_comparison.csv -->

---

# HBL closed at PKR 323.41 on 31 December 2025

In [Historical prediction](https://psx-stock-predictor.streamlit.app/), choose HBL and 31 December 2025. Switch between Daily and Weekly.

| Forecast | Starting close | Prediction | Outcome |
| :--- | ---: | :--- | :--- |
| Daily, 30 December | PKR 324.19 | Higher | Lower |
| Weekly, 23 December | PKR 320.48 | Higher | Higher |

Both models predicted a rise. Only the weekly model got the direction right because it started from a lower price.

<!-- Show the chart ending before the target date. Expand the eight input values. Try Sunday 21 December 2025 to demonstrate the missing-session warning. Source https://psx-stock-predictor.streamlit.app/ -->

---

# How the live forecast works

Choose **Live prediction** and check the date of the last available close. The app requests six months of daily quotes from Yahoo Finance.

The Python backend calculates the same eight indicators used for training. Streamlit displays the model estimates alongside the price and volume chart.

**Daily** predicts the next close. **Weekly** uses a separate model for the fifth trading session. Both compare against the displayed starting price.

<!-- Switch horizons. Check the quote date before describing the forecast. If the feed is unavailable, return to the HBL historical example. Source https://github.com/M-Ibrahim182/PSX_Stock_Predictor/blob/main/Deliverable%203/live.py -->

---

# The daily model had a small advantage in 2025

| Horizon | Test cases | Accuracy | Balanced accuracy | Baseline¹ |
| :--- | ---: | ---: | ---: | ---: |
| Daily | 2,245 | 52.20% | **51.88%** | 49.88% |
| Weekly | 2,169 | 50.25% | **50.00%** | 50.32% |

The daily model missed 715 of 1,101 rises. Weekly predictions performed near chance. Neither result supports using these estimates to make trading decisions.

[Explore the app](https://psx-stock-predictor.streamlit.app/) or [review the source code](https://github.com/M-Ibrahim182/PSX_Stock_Predictor).

<small>¹ The baseline predicts each stock’s most common training outcome. We report its balanced accuracy.</small>

<!-- Open Model results. Balanced accuracy averages the share of rises caught and the share of flat or lower closes identified correctly. Weekly windows overlap. Source https://github.com/M-Ibrahim182/PSX_Stock_Predictor/blob/main/Deliverable%203/predictor.py -->
