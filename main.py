from fastapi import FastAPI, HTTPException
from engine import analyze_market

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
        "bot": "simulation",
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
