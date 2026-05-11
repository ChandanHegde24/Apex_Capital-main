import html

import streamlit as st

from utils.news import fetch_news
from utils.sentiment import score_sentiment


def render_news_panel(ticker, asset_type):
    is_crypto = asset_type == "Crypto"
    st.subheader("Decentralized Crypto Signals" if is_crypto else "Latest Market News")
    spinner_text = "Fetching decentralized social and oracle signals..." if is_crypto else "Fetching headlines..."
    with st.spinner(spinner_text):
        articles = fetch_news(ticker, asset_type=asset_type)

    if not articles:
        if is_crypto:
            st.info(
                "No decentralized crypto signals found. Set NEYNAR_API_KEY for Farcaster "
                "or ETHEREUM_RPC_URL/CHAINLINK_RPC_URL for Chainlink feeds."
            )
        else:
            st.info("No news articles found. Try another ticker or set NEWSAPI_KEY.")
        return

    for article in articles:
        sentiment = article.get("sentiment") or score_sentiment(
            article.get("sentiment_text") or article.get("title", "")
        )
        title = html.escape(str(article.get("title", "Headline")))
        source = html.escape(str(article.get("source", "Source")))
        published = html.escape(str(article.get("published", "")))
        url = html.escape(str(article.get("url", "")), quote=True)
        protocol = html.escape(str(article.get("protocol", "")))
        metrics = html.escape(str(article.get("metrics", "")))
        kind = article.get("kind", "news")

        meta_parts = [source, published]
        if protocol and protocol.lower() not in source.lower():
            meta_parts.append(protocol)
        if metrics:
            meta_parts.append(metrics)
        meta_parts.append(f"Sentiment: {html.escape(str(sentiment))}")
        meta = " | ".join(part for part in meta_parts if part)

        if kind == "decentralized_social":
            link_label = "Open cast"
        elif kind == "oracle":
            link_label = "View feed"
        else:
            link_label = "Read article"
        link_html = (
            f"<a href='{url}' target='_blank' rel='noopener noreferrer' "
            f"style='color:#7B61FF; text-decoration:none;'>{link_label}</a>"
            if url
            else ""
        )

        st.markdown(
            f"""
            <div class="news-card">
                <div class="news-title">{title}</div>
                <div class="news-meta">{meta}</div>
                {link_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
