import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone


BINANCE_API = "https://data-api.binance.vision/api/v3/klines"


def get_market_data(symbol="BTCUSDT", interval="1h", limit=100):
    params = urllib.parse.urlencode({
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    })

    url = f"{BINANCE_API}?{params}"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "NEXUS-Trading-Bot"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode())

    return [float(candle[4]) for candle in data]


def calculate_ema(prices, period):
    if len(prices) < period:
        return None

    ema = sum(prices[:period]) / period
    multiplier = 2 / (period + 1)

    for price in prices[period:]:
        ema = (price - ema) * multiplier + ema

    return ema


def calculate_rsi(prices, period=14):
    if len(prices) <= period:
        return None

    changes = [
        prices[i] - prices[i - 1]
        for i in range(1, len(prices))
    ]

    gains = [max(change, 0) for change in changes]
    losses = [max(-change, 0) for change in changes]

    average_gain = sum(gains[:period]) / period
    average_loss = sum(losses[:period]) / period

    if average_loss == 0:
        return 100.0

    for i in range(period, len(gains)):
        average_gain = (
            average_gain * (period - 1) + gains[i]
        ) / period

        average_loss = (
            average_loss * (period - 1) + losses[i]
        ) / period

    if average_loss == 0:
        return 100.0

    rs = average_gain / average_loss
    return 100 - (100 / (1 + rs))


def analyze_market(symbol="BTCUSDT", interval="1h"):
    prices = get_market_data(symbol, interval)

    ema20 = calculate_ema(prices, 20)
    ema50 = calculate_ema(prices, 50)
    rsi = calculate_rsi(prices)

    if ema20 is None or ema50 is None or rsi is None:
        raise ValueError("Insufficient market data")

    if ema20 > ema50 and 50 < rsi < 70:
        signal = "BUY"
    elif ema20 < ema50 and 30 < rsi < 50:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "symbol": symbol,
        "interval": interval,
        "price": prices[-1],
        "ema20": round(ema20, 4),
        "ema50": round(ema50, 4),
        "rsi": round(rsi, 2),
        "signal": signal,
        "mode": "PAPER_TRADING",
        "real_orders": False,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
