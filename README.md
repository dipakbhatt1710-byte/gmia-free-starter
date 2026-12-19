# GMIA — Global Market Intelligence AI (Free Starter)

A starter Streamlit dashboard for a multi-asset watchlist. It downloads available market history through `yfinance`, calculates EMA20, EMA50 and RSI(14), and labels a transparent **Bullish / Bearish / Neutral bias**.

## Important limitations
- This is **not** an institutional data terminal and does not predict future prices reliably.
- Yahoo Finance data can be delayed, incomplete, rate-limited, or unavailable for some symbols/intervals.
- COT, options positioning, order-book depth, liquidation maps, whale flows and verified news are **not connected** in v1.
- The bias is a simple rule-based indicator, not a probability or a buy/sell recommendation.
- No stop-loss or target is fabricated. Validate signals and backtest before risking money.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free on Streamlit Community Cloud
1. Create a GitHub account and a new **public** repository named `gmia-free-starter`.
2. Upload `app.py`, `requirements.txt`, and `README.md`.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Choose the repository, branch `main`, and main file `app.py`.
5. Deploy. The dashboard URL will be provided by Streamlit.

Free hosting can sleep or have resource limits. A sleeping app cannot guarantee continuous scanning or 24/7 Telegram alerts.

## Telegram alerts (next phase)
Create a bot with Telegram's official `@BotFather`, keep the bot token private, and add a scheduled cloud worker. Do not commit tokens or API keys to GitHub. Use Streamlit secrets or the hosting provider's secret manager.

## Suggested v2 validation
- Store timestamped signals and subsequent returns.
- Backtest across multiple market regimes with fees and slippage.
- Report precision, false-positive rate, drawdown and sample size.
- Only send alerts when data is fresh and multiple independent conditions agree.
