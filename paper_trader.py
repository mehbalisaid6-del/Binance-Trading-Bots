
import os
from urllib.parse import urlparse, unquote

import psycopg
from psycopg.rows import dict_row

INITIAL_CAPITAL = 1000.0


def db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    parsed = urlparse(database_url)

    if not parsed.hostname or not parsed.username:
        raise RuntimeError("Invalid DATABASE_URL format")

    return psycopg.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        dbname=parsed.path.lstrip("/"),
        user=unquote(parsed.username),
        password=unquote(parsed.password or ""),
        sslmode="require",
        connect_timeout=15,
        row_factory=dict_row
    )


def ensure_account(conn):
    account = conn.execute(
        "SELECT id, balance FROM paper_account ORDER BY id LIMIT 1"
    ).fetchone()

    if account is None:
        account = conn.execute(
            """
            INSERT INTO paper_account (balance)
            VALUES (%s)
            RETURNING id, balance
            """,
            (INITIAL_CAPITAL,)
        ).fetchone()

    return account


def open_paper_trade(decision, price, stop_loss, take_profit, position_size):
    if decision not in ("BUY", "SELL"):
        raise ValueError("Decision must be BUY or SELL")

    if min(price, stop_loss, take_profit, position_size) <= 0:
        raise ValueError("Invalid trade values")

    with db_connection() as conn:
        ensure_account(conn)

        existing = conn.execute(
            "SELECT id FROM paper_trades WHERE status = 'OPEN' LIMIT 1"
        ).fetchone()

        if existing:
            raise ValueError("An open position already exists")

        conn.execute(
            """
            INSERT INTO paper_trades
            (side, entry_price, stop_loss, take_profit, quantity, status)
            VALUES (%s, %s, %s, %s, %s, 'OPEN')
            """,
            (decision, price, stop_loss, take_profit, position_size)
        )

    return get_paper_status()


def update_paper_trade(current_price):
    if current_price <= 0:
        raise ValueError("Invalid market price")

    with db_connection() as conn:
        position = conn.execute(
            """
            SELECT * FROM paper_trades
            WHERE status = 'OPEN'
            ORDER BY id LIMIT 1
            FOR UPDATE
            """
        ).fetchone()

        if position is None:
            return get_paper_status()

        side = position["side"]
        exit_reason = None

        if side == "BUY":
            if current_price <= float(position["stop_loss"]):
                exit_reason = "STOP_LOSS"
            elif current_price >= float(position["take_profit"]):
                exit_reason = "TAKE_PROFIT"

        elif side == "SELL":
            if current_price >= float(position["stop_loss"]):
                exit_reason = "STOP_LOSS"
            elif current_price <= float(position["take_profit"]):
                exit_reason = "TAKE_PROFIT"

        if exit_reason:
            entry = float(position["entry_price"])
            quantity = float(position["quantity"])

            pnl = (
                (current_price - entry) * quantity
                if side == "BUY"
                else (entry - current_price) * quantity
            )

            account = ensure_account(conn)

            conn.execute(
                """
                UPDATE paper_account
                SET balance = balance + %s, updated_at = NOW()
                WHERE id = %s
                """,
                (pnl, account["id"])
            )

            conn.execute(
                """
                UPDATE paper_trades
                SET exit_price = %s, pnl = %s, status = %s,
                    closed_at = NOW()
                WHERE id = %s
                """,
                (current_price, pnl, exit_reason, position["id"])
            )

    return get_paper_status()


def get_paper_status():
    with db_connection() as conn:
        account = ensure_account(conn)

        open_trade = conn.execute(
            """
            SELECT * FROM paper_trades
            WHERE status = 'OPEN'
            ORDER BY id LIMIT 1
            """
        ).fetchone()

        history = conn.execute(
            """
            SELECT * FROM paper_trades
            WHERE status != 'OPEN'
            ORDER BY id DESC
            """
        ).fetchall()

        trade_history = []

        for trade in history:
            trade_history.append({
                "side": trade["side"],
                "entry_price": float(trade["entry_price"]),
                "exit_price": float(trade["exit_price"]),
                "stop_loss": float(trade["stop_loss"]),
                "take_profit": float(trade["take_profit"]),
                "quantity": float(trade["quantity"]),
                "pnl": float(trade["pnl"]),
                "result": trade["status"],
                "opened_at": trade["opened_at"].isoformat(),
                "closed_at": trade["closed_at"].isoformat()
            })

        open_position = None

        if open_trade:
            open_position = {
                "side": open_trade["side"],
                "entry_price": float(open_trade["entry_price"]),
                "stop_loss": float(open_trade["stop_loss"]),
                "take_profit": float(open_trade["take_profit"]),
                "quantity": float(open_trade["quantity"]),
                "opened_at": open_trade["opened_at"].isoformat()
            }

        return {
            "system": "NEXUS Paper Trading Engine",
            "initial_capital": INITIAL_CAPITAL,
            "balance": round(float(account["balance"]), 4),
            "open_position": open_position,
            "completed_trades": len(trade_history),
            "trade_history": trade_history,
            "mode": "PAPER_TRADING",
            "real_orders": False
        }
