"""Run from the repository root with streamlit run "Deliverable 3/app.py"."""
from html import escape

import joblib
import pandas as pd
from predictor import WEEKLY, with_horizon
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from live import fetch

from predictor import DATA, MODEL, SCORES, CUTOFF, FEATURES, load_project, evaluate, metrics, predict

st.set_page_config(page_title="PSX | Stock Predictor", page_icon="📈", layout="wide")
st.html("""
<style>
.stMainBlockContainer {max-width:1240px;padding:3.6rem 4% 3rem}
header[data-testid=stHeader] {background:transparent}
.brand,.between {display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand {margin-bottom:6px}
.wordmark {display:flex;align-items:center;gap:12px;font-size:24px;font-weight:750;letter-spacing:-.9px}
.badge {font-size:13px;padding:6px 12px;border-radius:20px;background:#dff5ed;color:#08694e;font-weight:600}
.eyebrow {font-size:12px;letter-spacing:1.35px;font-weight:650;text-transform:uppercase}
.signal {background:#102c33;color:#fff;padding:26px;border-radius:18px;margin-bottom:4px}
.signal .eyebrow {color:#a8cfca}
.direction {font-size:34px;line-height:1.2;font-weight:650;margin:12px 0 22px;letter-spacing:-1px}
.track {height:9px;background:#ffb39a;border-radius:8px;overflow:hidden;margin:10px 0 22px}
.track div {background:#58e2b1;height:100%}
.note {font-size:14px;line-height:1.55;color:#c2d8d8}
.result {border-top:1px solid #ffffff35;margin:20px 0 8px;padding-top:18px}
[data-testid=stMetricValue] {font-size:clamp(20px,2.2vw,30px);font-weight:600;letter-spacing:-.7px}
[data-testid=stMetric] {padding:14px 18px;border:1px solid #849b9c44;border-radius:14px}
[data-baseweb=tab-list] {gap:24px}
[data-baseweb=tab] p {font-weight:600}
@media(max-width:640px){.wordmark{font-size:21px}.signal{padding:20px}[data-baseweb=tab-list]{gap:14px}}
</style>
<div class="brand"><div class="wordmark">
<svg width="38" height="38" viewBox="0 0 38 38" aria-hidden="true">
<rect width="38" height="38" rx="11" fill="#087960"/>
<path d="M9 27V20M16 27V14M23 27V18M30 27V9" stroke="#b4f9d6" stroke-width="3.5" stroke-linecap="round"/>
</svg>PSX Stock Predictor</div><div class="badge">Pakistan Stock Exchange · PKR</div></div>
""")


@st.cache_resource
def project(versions, weekly):
    prices, model, scores = load_project()
    if weekly:
        prices = with_horizon(prices, 5)
        model = joblib.load(WEEKLY)
        if getattr(model, "psx_horizon_", None) != 5 or list(model.feature_names_in_) != FEATURES:
            raise ValueError("Expected the five-session classifier.")
    return prices, model, scores, evaluate(prices, model)


horizon = st.radio("Forecast horizon", ["Daily · 1 session", "Weekly · 5 sessions"],
                   horizontal=True, key="horizon")
weekly = horizon.startswith("Weekly")
period = "5 sessions ahead" if weekly else "Next session"
target_close = "fifth trading session's close" if weekly else "next trading session's close"
try:
    files = (DATA, MODEL, SCORES, WEEKLY) if weekly else (DATA, MODEL, SCORES)
    prices, model, scores, test = project(tuple(p.stat().st_mtime_ns for p in files), weekly)
except FileNotFoundError as error:
    st.error(f"Missing project file — {error.filename}. Restore it and reload the app.")
    st.stop()
except Exception as error:
    st.error(f"Could not load the project. Check the dataset, saved model and package versions. {error}")
    st.stop()

accuracy, balanced, baseline, matrix = metrics(test)
green, coral = "#078566", "#d56546"


def chart(fig, height):
    fig.update_layout(height=height, margin=dict(l=4, r=8, t=12, b=4),
                      hovermode="x unified", showlegend=False, dragmode=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig.update_yaxes(gridcolor="rgba(128,148,151,.18)", zeroline=False)
    fig.update_xaxes(showgrid=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def history(frame):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.07,
                        row_heights=[.76, .24])
    fig.add_trace(go.Scatter(x=frame.Date, y=frame.Close, name="Close",
                             line=dict(color=green, width=2.4),
                             hovertemplate="PKR %{y:,.2f}<extra></extra>"), 1, 1)
    fig.add_trace(go.Bar(x=frame.Date, y=frame.Volume, name="Volume",
                         marker_color=[green if r >= 0 else coral for r in frame.Return1Pct],
                         opacity=.65, hovertemplate="%{y:,} shares<extra></extra>"), 2, 1)
    fig.update_yaxes(side="right")
    chart(fig, 330)


def direction(value):
    return "Higher" if value else "Flat or lower"


@st.cache_data(ttl=900, show_spinner=False)
def latest(symbol):
    return fetch(symbol)


@st.fragment(run_every="15m")
def predictor():
    mode = st.radio("Prediction mode", ["Historical prediction", "Live prediction"],
                    horizontal=True, label_visibility="collapsed")
    live = mode == "Live prediction"
    left, right = st.columns([1, 2])
    symbols = sorted(prices.Symbol.unique())
    symbol = left.selectbox("Stock", symbols, index=symbols.index("HBL") if "HBL" in symbols else 0)
    if live:
        if right.button("Refresh prices", icon=":material/refresh:"):
            latest.clear(symbol)
        try:
            with st.spinner(f"Checking {symbol}.KA daily prices…"):
                stock, checked = latest(symbol)
        except (OSError, KeyError, IndexError, ValueError, TypeError) as error:
            st.warning(f"Live prediction unavailable for {symbol}. {error} "
                       "Refresh prices or switch to historical prediction.")
            return
        session = stock.tail(1)
        date = session.Date.item()
        st.info(f"Using the {date:%d %b %Y} close to predict the {target_close}. "
                f"Yahoo Finance · checked {checked:%d %b, %H:%M} PKT.")
        st.caption("Daily data may be delayed. Checks every 15 minutes. Today's bar is eligible "
                   "after 17:00 PKT and the reported market close.")
    else:
        stock = prices[prices.Symbol == symbol]
        eligible = stock[stock.Ready & stock.NextDate.notna()]
        if eligible.empty:
            st.warning("No complete sessions for this stock.")
            return
        target = right.date_input("Date to predict", value=eligible.NextDate.max().date(),
                                  min_value=stock.Date.min().date(), max_value=stock.Date.max().date(),
                                  format="DD/MM/YYYY", key="historical_target")
        if target is None:
            st.warning("Choose a prediction date.")
            return
        session = eligible[eligible.NextDate == pd.Timestamp(target)]
        if session.empty:
            nearest = eligible.NextDate.iloc[(eligible.NextDate - pd.Timestamp(target)).abs().argmin()]
            st.warning(f"No eligible trading session on {target:%d %b %Y}. "
                       f"Try {nearest:%d %b %Y}. Weekends, holidays and incomplete histories are excluded.")
            return
        date = session.Date.item()
        st.caption(f"{period} · Using the {date:%d %b %Y} close to predict {target:%d %b %Y}. "
                   "The selected day's close is used only to check the result.")
        if date < CUTOFF:
            st.warning("This date precedes the test period. The model may have trained on this example.")
    try:
        label, rise = predict(model, session)
    except ValueError as error:
        st.warning(str(error))
        return
    row = session.iloc[0]
    a, b, c, d = st.columns(4)
    a.metric("Close · PKR", f"{row.Close:,.2f}")
    b.metric("Daily return", f"{row.Return1Pct:+.2f}%")
    c.metric("Shares traded", f"{row.Volume:,.0f}")
    d.metric("Relative volume · 20 days", f"{row.RelativeVolume20:.2f}×")
    graph, result = st.columns([1.9, 1], gap="medium")
    with graph:
        st.subheader(f"{symbol} · Price and volume")
        periods = ["1M", "3M", "6M"] if live else ["1M", "3M", "6M", "1Y", "All"]
        window = st.segmented_control("Chart period", periods,
                                      default="3M", label_visibility="collapsed") or "3M"
        months = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12, "All": 60}[window]
        frame = stock[(stock.Date <= date) & (stock.Date > date - pd.DateOffset(months=months))]
        history(frame)
        st.caption("Closing price in PKR above trading volume. Green bars mark nonnegative daily returns.")
    with result:
        if live:
            outcome = f"Forecast from the {date:%d %b %Y} close. Check the quote date for delays."
        elif pd.notna(row.NextClose):
            actual = int(row.NextClose > row.Close)
            outcome = f"""<div class="eyebrow">Actual · {row.NextDate:%d %b %Y}</div>
            <b>{direction(actual)} · PKR {row.NextClose:,.2f}</b>
            <div class="note">The prediction was {'correct' if actual == label else 'incorrect'}.</div>"""
        else:
            outcome = "No next-session close is available for comparison."
        st.html(f"""
        <div class="signal">
        <div class="eyebrow">{period} · {escape(symbol)}</div>
        <div class="direction" style="color:{'#58e2b1' if label else '#ffb39a'}">
        {'↗' if label else '↘'} {direction(label)}</div>
        <div class="between"><b>Higher {rise:.1%}</b><span>Flat or lower {1-rise:.1%}</span></div>
        <div class="track"><div style="width:{rise*100}%"></div></div>
        <div class="note">Model estimates for the {target_close} relative to PKR {row.Close:,.2f}.
        The model scored {balanced:.2%} balanced accuracy on 2025 data.</div>
        <div class="result">{outcome}</div></div>""")
        st.caption("These estimates are uncalibrated and unsuitable for trading decisions.")
    with st.expander("Inspect the eight model inputs"):
        st.dataframe(session[FEATURES].T.rename(columns={session.index[0]: "Value"}), width="stretch")
        st.caption("Pct fields are percentages. RelativeVolume20 is a ratio. The model receives only these eight values.")
    st.download_button("Download chart data", frame[["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"]]
                       .to_csv(index=False), f"{symbol}_{date:%Y%m%d}.csv", "text/csv")


def performance():
    st.subheader(f"{horizon} · 2025 test results")
    a, b, c = st.columns(3)
    a.metric("Accuracy", f"{accuracy:.2%}")
    b.metric("Balanced accuracy", f"{balanced:.2%}")
    c.metric("Baseline · balanced accuracy", f"{baseline:.2%}")
    st.write(f"Across {len(test):,} predictions, balanced accuracy was "
             f"{abs(balanced-baseline)*100:.2f} percentage points {'above' if balanced >= baseline else 'below'} "
             "the stock-by-stock majority baseline. "
             "This metric gives equal weight to each direction.")
    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("#### Balanced accuracy by stock")
        values = {s: metrics(group)[1]*100 for s, group in test.groupby("Symbol")}
        fig = go.Figure(go.Bar(x=list(values), y=list(values.values()),
                               marker_color=[green if v >= 50 else coral for v in values.values()],
                               hovertemplate="%{y:.2f}%<extra></extra>"))
        fig.add_hline(y=50, line_dash="dot", line_color="#819999")
        fig.update_yaxes(ticksuffix="%")
        chart(fig, 270)
    with right:
        st.markdown("#### Predicted vs. actual")
        st.dataframe(pd.DataFrame(matrix, index=["Actual flat/lower", "Actual higher"],
                                  columns=["Flat/lower", "Higher"]), width="stretch")
        st.write(f"The model missed {matrix[1,0]:,} of {matrix[1].sum():,} rises "
                 f"and predicted a rise on {matrix[0,1]:,} flat or lower outcomes.")
    if weekly:
        st.info("Weekly balanced accuracy is close to chance. Adjacent five-session forecasts "
                "overlap, so these results are not independent weekly observations.")
        return
    st.subheader("Did volume help?")
    tuned = scores.pivot(index="Model", columns="Features", values="After tuning (%)")
    gain = tuned["Price + volume"] - tuned["Price only"]
    st.write("Change in mean balanced accuracy after adding relative volume across five "
             "chronological validation rounds, in percentage points.")
    for col, (name, change) in zip(st.columns(len(gain)), gain.items()):
        col.metric(name, f"{change:+.2f} pp")
    st.dataframe(scores, hide_index=True, width="stretch")
    st.caption("Mean validation balanced accuracy before and after tuning. The 2025 test period was held back from model selection.")


def market():
    st.subheader("Historical market snapshot · 2025")
    dates = sorted(prices.loc[prices.Date >= CUTOFF, "Date"].unique(), reverse=True)
    day = st.selectbox("Market session", dates, format_func=lambda d: pd.Timestamp(d).strftime("%d %b %Y"))
    snapshot = prices[prices.Date == day].sort_values("Return1Pct", ascending=False)
    moves = snapshot.dropna(subset=["Return1Pct"])
    st.caption(f"{len(snapshot)} of {prices.Symbol.nunique()} stocks traded in the cleaned dataset. "
               "Returns require a previous session. Missing values are omitted from the chart.")
    if moves.empty:
        st.info("No daily returns available for this session.")
    else:
        fig = go.Figure(go.Bar(x=moves.Symbol, y=moves.Return1Pct,
                               marker_color=[green if r >= 0 else coral for r in moves.Return1Pct],
                               hovertemplate="%{y:+.2f}%<extra></extra>"))
        fig.update_yaxes(ticksuffix="%")
        chart(fig, 260)
    table = snapshot[["Symbol", "Open", "High", "Low", "Close", "Return1Pct", "Volume", "RelativeVolume20"]]
    st.dataframe(table.round(2), hide_index=True, width="stretch", height="content",
                 column_config={"Return1Pct": "Change (%)", "RelativeVolume20": "Relative volume (×)"})


forecast, overview, research, about = st.tabs(["Predictor", "Market", "Model results", "About"])
with forecast:
    predictor()
with overview:
    market()
with research:
    performance()
with about:
    st.subheader("Can trading volume help predict the next PSX close?")
    st.write("Group 7 · Data Science Technologies")
    st.markdown(f"""
**Data source**

We collected daily open, high, low, close and trading volume from Yahoo Finance using
yfinance for {prices.Symbol.nunique()} Pakistan Stock Exchange stocks. After removing
zero-volume records, the dataset contains {len(prices):,} rows from
{prices.Date.min():%d %b %Y} through {prices.Date.max():%d %b %Y}.

**Using the predictor**

Historical prediction uses the close one or five trading sessions before your chosen date.
Weekly forecasts compare the fifth session's close with the starting close, skipping non-trading days.
The chart stops before the target date. The actual close appears separately.
Live prediction fetches six months of daily prices from Yahoo Finance for the selected stock
and recalculates the eight inputs. A missing date in a single feed may be a holiday or a
data gap. Live and historical predictions share one saved model per horizon.

**Training and testing**

We compared three classifiers with and without volume. Five expanding time splits
kept training outcomes earlier than validation dates for the daily task.
The weekly classifier was fitted separately with the daily winner's settings.
Both gradient boosting models
use one-, five- and twenty-session returns, opening gap, intraday range,
open-to-close change, ten-session volatility and relative volume.
Training outcomes precede 2 January 2025. We exclude gaps between sessions when scoring.

**Limitations**

Performance is close to chance and varies by stock. Unadjusted prices can jump after
corporate actions. News, costs and future market conditions are outside the model.
The output describes direction only and provides no estimate of profit or price magnitude.
""")
