import os
import sqlite3
import requests
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, JSONResponse
from dotenv import load_dotenv

load_dotenv()

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/lead-intake")
DB_PATH = os.getenv("DB_PATH", "leads.db")

app = FastAPI(title="AI Lead Intake API (FastAPI + n8n)")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        raw_message TEXT,
        intent TEXT,
        name TEXT,
        company TEXT,
        requirement TEXT,
        confidence REAL,
        reply TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html>
<html>
<head><meta charset='utf-8'><title>Lead Intake</title></head>
<body style='font-family:Arial;max-width:820px;margin:40px auto;'>
  <h2>Lead Intake Form</h2>
  <form method='post' action='/lead'>
    <textarea name='message' rows='7' style='width:100%;padding:10px;' placeholder='Type lead message...'></textarea><br/><br/>
    <button style='padding:10px 16px;cursor:pointer;'>Submit</button>
  </form>
  <p><small>This form sends the lead to an n8n webhook for AI processing.</small></p>
  <hr/>
  <p><small>Workflow includes retries and fallback when LLM fails.</small></p>
</body></html>"""

@app.post("/lead")
def lead(message: str = Form(...)):
    message = (message or "").strip()
    if not message:
        return HTMLResponse("<p>Empty message.</p>", status_code=400)

    try:
        res = requests.post(N8N_WEBHOOK_URL, json={"message": message}, timeout=30)
        data = res.json()
    except Exception as e:
        data = {
            "ok": False,
            "error": f"Failed to reach workflow: {type(e).__name__}",
            "reply": "Thanks! We received your message. Our team will get back to you shortly."
        }

    return JSONResponse(data)

@app.post("/store")
def store(payload: dict):
    """n8n calls this endpoint to store the structured lead."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO leads (raw_message, intent, name, company, requirement, confidence, reply)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        payload.get("raw_message"),
        payload.get("intent"),
        payload.get("name"),
        payload.get("company"),
        payload.get("requirement"),
        float(payload.get("confidence", 0.0) or 0.0),
        payload.get("reply"),
    ))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/leads")
def list_leads(limit: int = 50):
    """View stored leads (for demo)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"ok": True, "items": rows}
