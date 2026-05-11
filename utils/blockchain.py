CRYPTO_PRESETS = {
    "Bitcoin": "BTC-USD",
    "Ethereum": "ETH-USD",
    "BNB": "BNB-USD",
    "Solana": "SOL-USD",
    "XRP": "XRP-USD",
    "Cardano": "ADA-USD",
    "Dogecoin": "DOGE-USD",
    "Polygon": "MATIC-USD",
}


def normalize_crypto_ticker(value):
    ticker = str(value or "").upper().strip()
    if not ticker:
        return ""
    for name, symbol in CRYPTO_PRESETS.items():
        if ticker == name.upper():
            return symbol
    if ticker in CRYPTO_PRESETS.values():
        return ticker
    if "-" in ticker:
        return ticker
    return f"{ticker}-USD"


def format_asset_price(price):
    if price >= 100:
        return f"${price:,.2f}"
    if price >= 1:
        return f"${price:,.4f}"
    return f"${price:,.6f}"
