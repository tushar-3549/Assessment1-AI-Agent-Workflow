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
