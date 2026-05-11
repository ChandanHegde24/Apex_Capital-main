# 🏔️ Apex Capital

Apex Capital is a comprehensive, institutional-grade financial analytics and stock prediction terminal built with Python and Streamlit. It serves as an all-in-one platform for analyzing traditional equities, ETFs, and cryptocurrencies by merging statistical forecasting with decentralized on-chain data.

## ✨ Core Features

### 🤖 Advanced Predictive Analytics
- **Multi-Model Forecasting:** Implements K-Nearest Neighbors (KNN), Linear Regression, ARIMA, and Long Short-Term Memory (LSTM) neural networks to project future asset prices.
- **Model Evaluation:** Automatically calculates RMSE and MAE for historical accuracy comparison across models.

### 🔒 Cryptographically Secure Search Ledger
- **Immutable History:** Every search query is hashed via SHA-256 and appended to a local, tamper-evident blockchain ledger (`search_blockchain.json`).
- **Integrity Validation:** A dedicated "Secure History" interface validates the hash chain on-the-fly, instantly flagging unauthorized modifications or data tampering.

### 🌐 Decentralized & Standard Market Intelligence
- **Standard Equities:** Fetches premium aggregated news via NewsAPI, falling back to Google News RSS feeds to ensure uninterrupted intelligence.
- **Decentralized Crypto Signals:** Bypasses traditional news for Crypto assets by fetching live, on-chain **Chainlink Oracle** prices and unfiltered social sentiment from the decentralized **Farcaster** network.
- **Sentiment Scoring:** Utilizes VADER to automatically score headlines and social posts as Positive, Negative, or Neutral.

### 📈 Resilient Data & Charting
- **Fault-Tolerant Pipeline:** Employs a robust data fetching mechanism with automatic retries via `yfinance`, gracefully falling back to `Stooq` if primary sources are rate-limited.
- **Interactive Dashboards:** Implements responsive Plotly charts for price action, volume analysis, MACD, RSI, and moving averages.
- **Portfolio Tools:** Built-in Systematic Investment Plan (SIP) calculator for mutual fund compounding forecasts.

## 🚀 Installation & Setup

### 1. Environment Preparation
It is highly recommended to use a virtual environment.
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

3. Set optional NewsAPI key:

```bash
setx NEWSAPI_KEY "your_key_here"
```

4. Run the app:

```bash
streamlit run app.py
```

## Notes
- LSTM requires TensorFlow; if it fails to import, the app will skip LSTM predictions.
- Data is fetched from Yahoo Finance via `yfinance`.
- Crypto data uses Yahoo Finance symbols such as `BTC-USD`, `ETH-USD`, and `SOL-USD`.
- News uses NewsAPI if configured, otherwise Google News RSS.
