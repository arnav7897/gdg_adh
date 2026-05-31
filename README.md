# Voice-First Property Management Assistant

Deployable hackathon MVP with:
- Voice/text maintenance ticket creation
- Ticket status lookup
- Policy Q&A with retrieval
- Sentiment-aware priority escalation

## Project Structure

- `frontend/` Next.js UI with browser speech input/output
- `backend/` FastAPI service and orchestration
- `data/` shared seed documents/data
- `backend/data/` backend-local copy of seed documents/data for safer deployment

## Backend API

- `GET /health`
- `POST /api/intent`
- `POST /api/tickets`
- `GET /api/tickets/{ticket_id}`
- `POST /api/qa`
- `POST /api/chat`

## Local Run (No Tests Required)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Optional full FAISS + embedding mode:

```bash
pip install -r requirements-rag.txt
ENABLE_FAISS_RAG=1 uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Deploy

### Backend on Render

- Service root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Env vars:
  - `ALLOWED_ORIGINS=https://<your-vercel-domain>`
  - `GROQ_API_KEY=<optional>`
  - `GROQ_MODEL=llama-3.3-70b-versatile`
  - `ENABLE_FAISS_RAG=0` (or `1` if you install `requirements-rag.txt`)

A starter Render manifest is included at `backend/render.yaml`.

### Frontend on Vercel

- Project root directory: `frontend`
- Env var:
  - `NEXT_PUBLIC_API_BASE=https://<your-render-backend-url>`

`frontend/vercel.json` is included.

## Notes

- Default retrieval mode is lexical for fast and stable deployments.
- Ticket data is stored in SQLite. On ephemeral hosts, data can reset on restart.
