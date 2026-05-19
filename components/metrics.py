import streamlit as st
import plotly.graph_objects as go


def render_trend_metrics(data, ticker):
    st.subheader(f"{ticker} Trend Analysis")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data["Date"],
            y=data["Close"],
            name="Close",
            line=dict(color="#7B61FF", width=1),
        )
    )
    fig.update_layout(
        template="plotly_dark",
        height=300,
        margin=dict(l=20, r=20, t=30, b=20),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False, showline=False)
    fig.update_yaxes(showgrid=False, showline=True, linecolor="#1E1E1E")
    st.plotly_chart(fig, use_container_width=True)

    vol_fig = go.Figure()
    vol_fig.add_trace(
        go.Scatter(
            x=data["Date"],
            y=data["Volume"],
            name="Volume",
            line=dict(color="#888", width=1),
        )
    )
    vol_fig.update_layout(
        template="plotly_dark",
        height=220,
        margin=dict(l=20, r=20, t=30, b=20),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    vol_fig.update_xaxes(showgrid=False, showline=False)
    vol_fig.update_yaxes(showgrid=False, showline=True, linecolor="#1E1E1E")
    st.plotly_chart(vol_fig, use_container_width=True)


def render_financial_and_shareholding(info, ticker):
    if not info:
        return

    insider = info.get("heldPercentInsiders")
    institution = info.get("heldPercentInstitutions")
    
    has_shareholding = insider is not None and institution is not None and (insider > 0 or institution > 0)
    
    metrics = {
        "Gross Margin": info.get("grossMargins"),
        "Operating Margin": info.get("operatingMargins"),
        "Profit Margin": info.get("profitMargins"),
        "Return on Equity": info.get("returnOnEquity")
    }
    valid_metrics = {k: v for k, v in metrics.items() if v is not None}
    has_financials = len(valid_metrics) > 0

    if not has_shareholding and not has_financials:
        return

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    st.subheader(f"{ticker} Fundamentals")

    col1, col2 = st.columns(2)

    with col1:
        if has_shareholding:
            retail = max(0, 1 - (insider + institution))
            fig_share = go.Figure(data=[go.Pie(
                labels=["Insiders", "Institutions", "Public/Other"],
                values=[insider, institution, retail],
                hole=.4,
                marker_colors=["#7B61FF", "#1E1E1E", "#888"]
            )])
            fig_share.update_layout(
                title="Shareholding Pattern",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                margin=dict(l=20, r=20, t=40, b=20),
            )
            st.plotly_chart(fig_share, use_container_width=True)
        else:
            st.info("Shareholding data not available.")

    with col2:
        if has_financials:
            fig_fin = go.Figure(data=[go.Bar(
                x=list(valid_metrics.keys()),
                y=list(valid_metrics.values()),
                marker_color="#7B61FF"
            )])
            fig_fin.update_layout(
                title="Financial Performance (%)",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                margin=dict(l=20, r=20, t=40, b=20),
            )
            fig_fin.update_yaxes(tickformat=".1%")
            st.plotly_chart(fig_fin, use_container_width=True)
        else:
            st.info("Financial performance metrics not available.")
