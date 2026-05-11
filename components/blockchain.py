import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.blockchain import format_asset_price


def _period_return(series, days):
    if len(series) <= days:
        return None
    start = float(series.iloc[-days - 1])
    end = float(series.iloc[-1])
    if start == 0:
        return None
    return ((end - start) / start) * 100


def _format_percent(value):
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:+.2f}%"


def render_blockchain_panel(data, ticker):
    st.subheader(f"Blockchain Asset: {ticker}")

    close = data["Close"].dropna()
    daily_returns = close.pct_change().dropna()
    latest_price = float(close.iloc[-1])

    seven_day = _period_return(close, 7)
    thirty_day = _period_return(close, 30)
    volatility = daily_returns.tail(30).std() * math.sqrt(365) * 100 if not daily_returns.empty else None
    max_price = close.cummax()
    drawdown = ((close / max_price) - 1).min() * 100 if not close.empty else None

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Latest Price", format_asset_price(latest_price))
    col2.metric("7D Return", _format_percent(seven_day))
    col3.metric("30D Return", _format_percent(thirty_day))
    col4.metric("30D Volatility", _format_percent(volatility))

    col5, col6 = st.columns(2)
    col5.metric("Max Drawdown", _format_percent(drawdown))
    col6.metric("Latest Volume", f"{float(data['Volume'].iloc[-1]):,.0f}")

    price_fig = go.Figure()
    price_fig.add_trace(
        go.Scatter(
            x=data["Date"],
            y=data["Close"],
            name="Close",
            line=dict(color="#7B61FF", width=1),
        )
    )
    if "MA50" in data:
        price_fig.add_trace(
            go.Scatter(
                x=data["Date"],
                y=data["MA50"],
                name="MA50",
                line=dict(color="#F5F5F5", width=1),
            )
        )
    if "MA200" in data:
        price_fig.add_trace(
            go.Scatter(
                x=data["Date"],
                y=data["MA200"],
                name="MA200",
                line=dict(color="#888", width=1),
            )
        )
    price_fig.update_layout(
        template="plotly_dark",
        height=320,
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    price_fig.update_xaxes(showgrid=False, showline=False)
    price_fig.update_yaxes(showgrid=False, showline=True, linecolor="#1E1E1E")
    st.plotly_chart(price_fig, use_container_width=True)

    returns_df = pd.DataFrame(
        {
            "Date": data.loc[daily_returns.index, "Date"].values,
            "Daily Return": daily_returns.values * 100,
        }
    )
    st.line_chart(returns_df.set_index("Date"), use_container_width=True)
