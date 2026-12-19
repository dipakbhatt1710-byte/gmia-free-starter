import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timezone
import requests

st.set_page_config(page_title="GMIA | Global Market Intelligence AI", page_icon="📡", layout="wide")

st.markdown("""
<style>
.stApp {background:#0b1020;color:#e8eefc}
[data-testid="stMetric"] {background:#121a2e;padding:14px;border:1px solid #26334f;border-radius:12px}
.block-container {padding-top:1.4rem}
</style>
""", unsafe_allow_html=True)

st.title("📡 GMIA — Global Market Intelligence AI")
st.caption("Free cloud starter • Market monitoring, transparent indicators and watchlist alerts")
st.warning("Research tool only — not financial advice. Prices may be delayed or unavailable. No trade is guaranteed.")

ASSETS = {
    "BTC-USD":"Bitcoin", "ETH-USD":"Ethereum", "SOL-USD":"Solana",
    "EURUSD=X":"EUR/USD", "GBPUSD=X":"GBP/USD", "JPY=X":"USD/JPY",
    "GC=F":"Gold Futures", "SI=F":"Silver Futures",
    "^NSEI":"NIFTY 50", "^NSEBANK":"BANK NIFTY",
    "^GSPC":"S&P 500", "^IXIC":"NASDAQ Composite",
    "RELIANCE.NS":"Reliance", "TCS.NS":"TCS", "HDFCBANK.NS":"HDFC Bank"
}

@st.cache_data(ttl=90, show_spinner=False)
def get_history(ticker, period="5d", interval="15m"):
    return yf.download(ticker, period=period, interval=interval, progress=False, auto_adjust=True)

def analyse(df):
    if df is None or df.empty or "Close" not in df:
        return None
    close = df["Close"].dropna()
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    if len(close) < 30:
        return None
    last = float(close.iloc[-1])
    ema20 = float(close.ewm(span=20).mean().iloc[-1])
    ema50 = float(close.ewm(span=50).mean().iloc[-1])
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = float((100 - (100 / (1 + rs))).iloc[-1])
    ret = float(close.pct_change().iloc[-1] * 100)
    if last > ema20 > ema50 and rsi >= 55:
        bias = "Bullish"
    elif last < ema20 < ema50 and rsi <= 45:
        bias = "Bearish"
    else:
        bias = "Neutral"
    return {"price":last, "ema20":ema20, "ema50":ema50, "rsi":rsi, "change":ret, "bias":bias}

with st.sidebar:
    st.header("⚙️ Scanner settings")
    selected = st.multiselect("Watchlist", list(ASSETS), default=list(ASSETS)[:9], format_func=lambda x: f"{ASSETS[x]} ({x})")
    period = st.selectbox("History", ["5d","1mo","3mo"], index=0)
    interval = st.selectbox("Chart interval", ["15m","30m","1h","1d"], index=0)
    st.caption("Yahoo Finance availability and intervals vary by asset and region.")
    refresh = st.button("↻ Refresh data")

if refresh:
    st.cache_data.clear()

st.caption("Last page refresh: " + datetime.now().strftime("%d %b %Y, %H:%M:%S"))
rows, raw = [], {}
progress = st.progress(0)
for i, ticker in enumerate(selected):
    try:
        df = get_history(ticker, period, interval)
        raw[ticker] = df
        a = analyse(df)
        if a:
            rows.append({"Asset":ASSETS[ticker], "Ticker":ticker, "Last":a["price"],
                         "Change %":a["change"], "RSI(14)":a["rsi"], "Bias":a["bias"]})
    except Exception:
        pass
    progress.progress((i+1)/max(len(selected),1))
progress.empty()

if rows:
    table = pd.DataFrame(rows)
    c1,c2,c3 = st.columns(3)
    c1.metric("Assets scanned", len(table))
    c2.metric("Bullish", int((table["Bias"]=="Bullish").sum()))
    c3.metric("Bearish", int((table["Bias"]=="Bearish").sum()))
    st.subheader("🌐 Market scanner")
    st.dataframe(table, use_container_width=True, hide_index=True,
                 column_config={"Last":st.column_config.NumberColumn(format="%.5f"),
                                "Change %":st.column_config.NumberColumn(format="%.2f%%"),
                                "RSI(14)":st.column_config.NumberColumn(format="%.1f")})
    st.subheader("📈 Asset detail")
    choice = st.selectbox("Choose an asset", [r["Ticker"] for r in rows], format_func=lambda x:f"{ASSETS[x]} ({x})")
    df = raw[choice]
    a = analyse(df)
    if a:
        x1,x2,x3,x4 = st.columns(4)
        x1.metric("Latest available price", f"{a['price']:.5f}")
        x2.metric("RSI (14)", f"{a['rsi']:.1f}")
        x3.metric("EMA 20", f"{a['ema20']:.5f}")
        x4.metric("EMA 50", f"{a['ema50']:.5f}")
        st.line_chart(df["Close"], use_container_width=True)
        st.info(f"Rule-based bias: **{a['bias']}**. This is an indicator summary, not a validated prediction or entry signal.")
        st.write("**Signal logic:** bullish only when price > EMA20 > EMA50 and RSI ≥ 55; bearish only when price < EMA20 < EMA50 and RSI ≤ 45; otherwise neutral.")
else:
    st.error("No usable price data returned. Try another interval, period, or asset.")

st.subheader("🧭 Intelligence modules — data status")
st.write("- **Price/technical scan:** available when Yahoo Finance returns data.")
st.write("- **COT / institutional positioning:** not connected in this starter; CFTC data is weekly and lagged.")
st.write("- **Options skew / order book / liquidations / whale flows:** not connected; these require dedicated data providers.")
st.write("- **News and economic calendar:** not connected yet; add verified feeds before using event-driven alerts.")

st.caption("GMIA Free Starter v1.0 • Do not use this app alone to make trading decisions.")
