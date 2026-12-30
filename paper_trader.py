from datetime import datetime, timezone

INITIAL_CAPITAL = 1000.0

account = {
    "initial_capital": INITIAL_CAPITAL,
    "balance": INITIAL_CAPITAL,
    "open_position": None,
    "trade_history": [],
    "mode": "PAPER_TRADING",
    "real_orders": False
}


def open_paper_trade(decision, price, stop_loss, take_profit,
                     position_size):

    if account["open_position"] is not None:
        raise ValueError("An open position already exists")

    if decision not in ("BUY", "SELL"):
        raise ValueError("Decision must be BUY or SELL")

    if price <= 0 or position_size <= 0:
        raise ValueError("Invalid price or position size")

    account["open_position"] = {
        "side": decision,
        "entry_price": price,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "quantity": position_size,
        "opened_at": datetime.now(timezone.utc).isoformat()
    }

    return get_paper_status()


def update_paper_trade(current_price):

    position = account["open_position"]

    if position is None:
        return get_paper_status()

    if current_price <= 0:
        raise ValueError("Invalid market price")

    side = position["side"]
    exit_reason = None

    if side == "BUY":
        if current_price <= position["stop_loss"]:
            exit_reason = "STOP_LOSS"
        elif current_price >= position["take_profit"]:
            exit_reason = "TAKE_PROFIT"

    elif side == "SELL":
        if current_price >= position["stop_loss"]:
            exit_reason = "STOP_LOSS"
        elif current_price <= position["take_profit"]:
            exit_reason = "TAKE_PROFIT"

    if exit_reason:
        entry = position["entry_price"]
        quantity = position["quantity"]

        if side == "BUY":
            pnl = (current_price - entry) * quantity
        else:
            pnl = (entry - current_price) * quantity

        account["balance"] += pnl

        trade = {
            **position,
            "exit_price": current_price,
            "pnl": round(pnl, 4),
            "result": exit_reason,
            "closed_at": datetime.now(timezone.utc).isoformat()
        }

        account["trade_history"].append(trade)
        account["open_position"] = None

    return get_paper_status()


def get_paper_status():

    return {
        "system": "NEXUS Paper Trading Engine",
        "initial_capital": account["initial_capital"],
        "balance": round(account["balance"], 4),
        "open_position": account["open_position"],
        "completed_trades": len(account["trade_history"]),
        "trade_history": account["trade_history"],
        "mode": "PAPER_TRADING",
        "real_orders": False
    }
