from fastapi import FastAPI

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
