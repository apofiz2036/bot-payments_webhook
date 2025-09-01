import os
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from db_adapter import top_up_limits_db

load_dotenv()
SQLITE_DB = os.getenv("SQLITE_DB")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

app = FastAPI()

@app.post("/webhook")
async def webhook(request: Request):
    # Проверка секрета
    client_secret = request.headers.get("X-Webhook-Secret", "").strip()
    if not WEBHOOK_SECRET or WEBHOOK_SECRET != client_secret:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    # Читаем JSON
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    public_id = str(data.get("public_id", "")).strip()
    status = str(data.get("status", "")).strip().lower()
    amount = data.get("amount", 0)

    try:
        amount = int(amount)
    except (TypeError, ValueError):
        amount = 0

    if status == "succeeded" and public_id and amount > 0:
        ok, user_id = await top_up_limits_db(SQLITE_DB, public_id, amount)
        if ok:
            return {"status": "ok", "user_id": user_id, "added": amount}
        else:
            return {"status": "error", "message": "public_id not found"}
    else:
        return {"status": "ignored", "message": "not succeeded or missing fields"}


@app.get("/health")
async def health():
    return {"status": "ok"}
    