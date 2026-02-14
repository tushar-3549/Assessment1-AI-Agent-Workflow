# Assessment 1 — AI Agent Workflow Automation (n8n + LLM)

## Objective

Design and implement an AI-driven automation workflow for handling incoming leads.
The system accepts a lead message via a web form/API, uses an LLM to classify intent and extract key fields, stores structured data, and returns an automated response with error handling and fallback.

---

## System Overview

**Components**

- **FastAPI Backend** (`backend/app.py`)
  - Web form UI: `GET /`
  - API: `POST /lead` (forwards message to n8n)
  - Datastore endpoint for n8n: `POST /store` (stores into SQLite)
  - Demo viewer: `GET /leads`
- **n8n Workflow** (`n8n/workflow_lead_intake.json`)
  - Webhook trigger
  - LLM classification + extraction
  - JSON validation + fallback (rule-based)
  - LLM response generation
  - Store lead with retry

**Flow**

1. User submits lead message (form or API).
2. Backend forwards to n8n webhook.
3. n8n classifies (Sales/Support/Spam), extracts fields (name/company/requirement), generates reply, stores lead, returns response.

---

## Prompt Strategy (Must Explain)

### Prompt 1 — Classification + Extraction

- Output **JSON only** (no extra text).
- Fixed schema: `intent`, `name`, `company`, `requirement`, `confidence`, `reason`.
- Unknown fields must be `null`.
- “Do not invent facts.”
- Temperature: **0**.

### Prompt 2 — Auto-Reply

- Short professional reply (<= 80 words).
- Rules:
  - Spam → politely decline.
  - Sales → ask 2 clarifying questions + propose a short call.
  - Support → acknowledge + ask for 2 key details.
- Temperature: **0.2**.

---

## How Hallucinations Are Reduced (Must Explain)

1. **Schema enforcement** (JSON-only output).
2. **No-invention rule** (unknown → null).
3. **Low temperature** for extraction.
4. **Validation step**: parse JSON; if invalid, trigger fallback.
5. **Fallback classification** ensures safe behavior if LLM fails (quota/network/invalid JSON).

---

## Error Handling & Retry (Must Explain)

- Empty input is rejected early.
- The store step uses **retry** (max 3 tries).
- LLM failure: invalid JSON or API error triggers rule-based fallback + safe generic reply.
- Backend failure to reach n8n returns safe “received” reply.

---

## Run Instructions

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload --port 8001
```

Open:

- UI: http://127.0.0.1:8001/
- Leads: http://127.0.0.1:8001/leads

### n8n

1. Start n8n (local or docker).
2. Import `n8n/workflow_lead_intake.json`.
3. Set OpenAI credentials inside the two OpenAI nodes.
4. Webhook URL (default): `http://localhost:5678/webhook/lead-intake`

---

**Screenshot UI**
![alt text](docs/image.png)

1. Start backend:
   - uvicorn app:app --reload --port 8001
   - Open http://127.0.0.1:8001/

2. Start n8n and open the workflow.
   - Show Webhook URL.

3. Demo 3 scenarios:
   - Sales message
   - Support message
   - Spam message

4. Show data stored:
   - Open http://127.0.0.1:8001/leads

5. Optional fallback demo:
   - disable OpenAI credentials
   - submit again and show rule-based fallback response
