import os
from datetime import datetime, timezone

import requests
import feedparser
import streamlit as st


CRYPTO_ASSET_NAMES = {
    "BTC": "Bitcoin",
    "ETH": "Ethereum",
    "BNB": "BNB",
    "SOL": "Solana",
    "XRP": "XRP",
    "ADA": "Cardano",
    "DOGE": "Dogecoin",
    "MATIC": "Polygon",
}

CHAINLINK_ETHEREUM_FEEDS = {
    "BTC": {
        "address": "0xF4030086522a5bEEa4988F8cA5B36dbc97BeE88c",
        "data_url": "https://data.chain.link/ethereum/mainnet/crypto-usd/btc-usd",
        "network": "Ethereum Mainnet",
    },
    "ETH": {
        "address": "0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419",
        "data_url": "https://data.chain.link/ethereum/mainnet/crypto-usd/eth-usd",
        "network": "Ethereum Mainnet",
    },
}

LATEST_ROUND_DATA_SELECTOR = "0xfeaf968c"
DECIMALS_SELECTOR = "0x313ce567"


@st.cache_data(ttl=900)
def fetch_news(ticker, asset_type="Stocks", max_items=8):
    if str(asset_type).lower() == "crypto":
        return fetch_decentralized_crypto_feed(ticker, max_items=max_items)

    return fetch_standard_news(ticker, max_items=max_items)


def fetch_standard_news(ticker, max_items=8):
    api_key = os.getenv("NEWSAPI_KEY", "")
    if api_key:
        url = (
            "https://newsapi.org/v2/everything"
            f"?q={ticker}&sortBy=publishedAt&pageSize={max_items}&apiKey={api_key}"
        )
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            articles = []
            for item in data.get("articles", []):
                articles.append(
                    {
                        "title": item.get("title"),
                        "source": item.get("source", {}).get("name"),
                        "url": item.get("url"),
                        "published": item.get("publishedAt", ""),
                        "kind": "news",
                    }
                )
            return articles

    rss_url = f"https://news.google.com/rss/search?q={ticker}+stock&hl=en-US&gl=US&ceid=US:en"
    feed = feedparser.parse(rss_url)
    articles = []
    for entry in feed.entries[:max_items]:
        articles.append(
            {
                "title": entry.get("title"),
                "source": entry.get("source", {}).get("title", "Google News"),
                "url": entry.get("link"),
                "published": entry.get("published", ""),
                "kind": "news",
            }
        )
    return articles


def fetch_decentralized_crypto_feed(ticker, max_items=8):
    symbol = _crypto_base_symbol(ticker)
    if not symbol:
        return []

    articles = []
    oracle_item = _fetch_chainlink_oracle_snapshot(symbol)
    if oracle_item:
        articles.append(oracle_item)

    remaining = max(max_items - len(articles), 0)
    if remaining:
        articles.extend(_fetch_farcaster_casts(symbol, max_items=remaining))

    return articles[:max_items]


def _fetch_farcaster_casts(symbol, max_items=8):
    api_key = os.getenv("NEYNAR_API_KEY", "")
    if not api_key:
        return []

    asset_name = CRYPTO_ASSET_NAMES.get(symbol, symbol)
    query = f'({symbol} | ${symbol} | "{asset_name}") + (crypto | token | blockchain | defi | price)'
    try:
        resp = requests.get(
            "https://api.neynar.com/v2/farcaster/cast/search/",
            headers={"x-api-key": api_key},
            params={
                "q": query,
                "limit": min(max_items, 25),
                "mode": "hybrid",
                "sort_type": "desc_chron",
            },
            timeout=10,
        )
        resp.raise_for_status()
    except requests.RequestException:
        return []

    try:
        casts = resp.json().get("result", {}).get("casts", [])
    except ValueError:
        return []

    articles = []
    for cast in casts[:max_items]:
        text = str(cast.get("text") or "").strip()
        if not text:
            continue

        author = cast.get("author") or {}
        username = (
            author.get("username")
            or author.get("display_name")
            or f"fid-{author.get('fid', 'unknown')}"
        )
        cast_hash = cast.get("hash", "")
        url = f"https://warpcast.com/{username}/{cast_hash}" if cast_hash and username else ""
        reactions = cast.get("reactions") or {}
        replies = cast.get("replies") or {}
        metrics = (
            f"Likes: {reactions.get('likes_count', 0)} | "
            f"Recasts: {reactions.get('recasts_count', 0)} | "
            f"Replies: {replies.get('count', 0)}"
        )

        articles.append(
            {
                "title": _compact_text(text),
                "source": f"Farcaster @{username}",
                "url": url,
                "published": cast.get("timestamp", ""),
                "protocol": "Farcaster",
                "kind": "decentralized_social",
                "metrics": metrics,
                "sentiment_text": text,
            }
        )

    return articles


def _fetch_chainlink_oracle_snapshot(symbol):
    rpc_url = os.getenv("ETHEREUM_RPC_URL") or os.getenv("CHAINLINK_RPC_URL")
    feed = CHAINLINK_ETHEREUM_FEEDS.get(symbol)
    feed_address = os.getenv(f"CHAINLINK_{symbol}_USD_FEED", feed.get("address") if feed else "")
    if not rpc_url or not _is_valid_evm_address(feed_address):
        return None

    try:
        latest_round_data = _eth_call(rpc_url, feed_address, LATEST_ROUND_DATA_SELECTOR)
        decimals_data = _eth_call(rpc_url, feed_address, DECIMALS_SELECTOR)
        words = _split_abi_words(latest_round_data)
        if len(words) < 5:
            return None

        answer = _decode_int256(words[1])
        updated_at = int(words[3], 16)
        decimals = int(decimals_data, 16)
        price = answer / (10**decimals)
    except (requests.RequestException, KeyError, TypeError, ValueError, ZeroDivisionError):
        return None

    network = feed.get("network", "EVM Mainnet") if feed else "EVM Mainnet"
    data_url = feed.get("data_url", "") if feed else ""
    published = ""
    if updated_at:
        published = datetime.fromtimestamp(updated_at, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return {
        "title": f"Chainlink {symbol}/USD oracle reports ${price:,.2f}",
        "source": f"Chainlink Data Feed ({network})",
        "url": data_url,
        "published": published,
        "protocol": "Chainlink",
        "kind": "oracle",
        "metrics": f"Feed: {feed_address[:6]}...{feed_address[-4:]}",
        "sentiment": "On-chain reference",
        "sentiment_text": f"{symbol} USD oracle price {price}",
    }


def _eth_call(rpc_url, contract_address, data):
    resp = requests.post(
        rpc_url,
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "eth_call",
            "params": [{"to": contract_address, "data": data}, "latest"],
        },
        timeout=10,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("error"):
        raise ValueError(payload["error"])
    return str(payload["result"]).removeprefix("0x")


def _crypto_base_symbol(ticker):
    symbol = str(ticker or "").upper().strip().replace("$", "")
    if not symbol:
        return ""
    return symbol.split("-")[0].split("/")[0]


def _compact_text(text, max_length=220):
    clean = " ".join(str(text).split())
    if len(clean) <= max_length:
        return clean
    return f"{clean[: max_length - 1].rstrip()}..."


def _split_abi_words(hex_data):
    return [hex_data[i : i + 64] for i in range(0, len(hex_data), 64)]


def _decode_int256(hex_word):
    value = int(hex_word, 16)
    if value >= 2**255:
        value -= 2**256
    return value


def _is_valid_evm_address(value):
    address = str(value or "")
    return address.startswith("0x") and len(address) == 42
