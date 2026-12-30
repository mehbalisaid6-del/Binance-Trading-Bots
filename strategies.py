from engine import get_market_data, calculate_ema, calculate_rsi
from datetime import datetime, timezone


def trend_bot(symbol="BTCUSDT"):
    prices = get_market_data(symbol, "1h", 100)

    ema20 = calculate_ema(prices, 20)
    ema50 = calculate_ema(prices, 50)

    if ema20 > ema50:
        signal = "BUY"
    elif ema20 < ema50:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "bot": "Trend Bot",
        "timeframe": "1h",
        "signal": signal,
        "ema20": round(ema20, 2),
        "ema50": round(ema50, 2)
    }


def momentum_bot(symbol="BTCUSDT"):
    prices = get_market_data(symbol, "15m", 100)
    rsi = calculate_rsi(prices)

    if rsi > 55:
        signal = "BUY"
    elif rsi < 45:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "bot": "Momentum Bot",
        "timeframe": "15m",
        "signal": signal,
        "rsi": round(rsi, 2)
    }


def scalping_bot(symbol="BTCUSDT"):
    prices = get_market_data(symbol, "5m", 100)

    ema5 = calculate_ema(prices, 5)
    ema13 = calculate_ema(prices, 13)
    rsi = calculate_rsi(prices)

    if ema5 > ema13 and rsi > 55:
        signal = "BUY"
    elif ema5 < ema13 and rsi < 45:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "bot": "Scalping Bot",
        "timeframe": "5m",
        "signal": signal,
        "ema5": round(ema5, 2),
        "ema13": round(ema13, 2),
        "rsi": round(rsi, 2)
    }


def run_all_bots(symbol="BTCUSDT"):
    return {
        "system": "NEXUS Multi-Bot",
        "symbol": symbol,
        "mode": "PAPER_TRADING",
        "real_orders": False,
        "results": [
            trend_bot(symbol),
            momentum_bot(symbol),
            scalping_bot(symbol)
        ],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
