def analyze_risk(results, price, capital=1000):
    if price <= 0 or capital <= 0:
        raise ValueError("Price and capital must be positive")

    buy_count = sum(
        1 for bot in results if bot["signal"] == "BUY"
    )

    sell_count = sum(
        1 for bot in results if bot["signal"] == "SELL"
    )

    if buy_count >= 2 and buy_count > sell_count:
        decision = "BUY"
    elif sell_count >= 2 and sell_count > buy_count:
        decision = "SELL"
    else:
        decision = "HOLD"

    risk_percent = 1
    risk_amount = capital * risk_percent / 100
    reward_ratio = 2

    if decision == "BUY":
        stop_loss = price * 0.99
        take_profit = price * 1.02

    elif decision == "SELL":
        stop_loss = price * 1.01
        take_profit = price * 0.98

    else:
        return {
            "decision": "HOLD",
            "reason": "No clear majority between bots",
            "buy_votes": buy_count,
            "sell_votes": sell_count,
            "virtual_capital": capital,
            "mode": "PAPER_TRADING",
            "real_orders": False
        }

    risk_distance = abs(price - stop_loss)
    position_size = risk_amount / risk_distance

    return {
        "system": "NEXUS Risk Manager",
        "decision": decision,
        "buy_votes": buy_count,
        "sell_votes": sell_count,
        "entry_price": round(price, 2),
        "stop_loss": round(stop_loss, 2),
        "take_profit": round(take_profit, 2),
        "risk_percent": risk_percent,
        "risk_amount": round(risk_amount, 2),
        "position_size": round(position_size, 6),
        "virtual_capital": capital,
        "mode": "PAPER_TRADING",
        "real_orders": False
    }
