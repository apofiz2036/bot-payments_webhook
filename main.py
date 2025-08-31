import os
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from db_adapter import top_up_limits_db

load_dotenv()
SQLITE_DB = os.getenv("SQLITE_DB")

app = FastAPI()

@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()
    public_id = str(data.get("public_id", "")).strip()
    status = data.get("status")
    amount = data.get("amount")

    amount = int(amount)

    if status == "succeeded" and public_id and amount > 0:
        ok, user_id = await top_up_limits_db(SQLITE_DB, public_id, amount)
        if ok:
            return {"status": "ok", "user_id": user_id, "added": amount}
        else:
            return {"status": "error", "message": "public_id not found"}
    else:
        return {"status": "ignored", "message": "not succeeded or missing fields"}
    
    