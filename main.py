from fastapi import FastAPI, HTTPException
from engine import analyze_market
from strategies import run_all_bots
from risk_manager import analyze_risk

app = FastAPI(title="NEXUS Trading Bot")


@app.get("/")
def home():
    return {
        "system": "NEXUS Trading Bot",
        "status": "online",
        "mode": "paper_trading"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/bot/status")
def bot_status():
    return {
        "bot": "NEXUS Multi-Bot",
        "active": True,
        "real_trading": False,
        "capital": 0
    }


@app.get("/market/analyze")
def market_analyze(symbol: str = "BTCUSDT", interval: str = "1h"):
    try:
        return analyze_market(symbol, interval)
    except Exception as error:
        raise HTTPException(status_code=502, detail=str(error))


@app.get("/bots/run")
def bots_run(symbol: str = "BTCUSDT"):
    try:
        return run_all_bots(symbol)
    except Exception as error:
        raise HTTPException(status_code=502, detail=str(error))


@app.get("/risk/analyze")
def risk_analyze(symbol: str = "BTCUSDT", capital: float = 1000):
    try:
        market = analyze_market(symbol, "1h")
        bots = run_all_bots(symbol)

        return analyze_risk(
            bots["results"],
            market["price"],
            capital
        )
    except Exception as error:
        raise HTTPException(status_code=502, detail=str(error))
