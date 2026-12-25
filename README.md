# Vehicle Damage AI

An AI-powered system that turns free-text WhatsApp messages about vehicle damage into structured, validated, and routed maintenance reports.

A driver or employee sends a plain message such as *"the bus 1234567 has a broken mirror and a cracked windshield"* — the system extracts the vehicle number, verifies the vehicle against Israel's Ministry of Transport open data (data.gov.il), classifies the damage type and severity with a local LLM, asks for missing event details when needed, and routes the report to the correct maintenance department, with email escalation for critical cases.

Built as the final project of the **AI Engineer course at Naya College**, by a senior Oracle / SQL Server DBA — combining enterprise database experience with modern AI engineering.

## How it works

WhatsApp free-text message → FastAPI endpoint `POST /messages` → LangGraph workflow (stateful, checkpointed):
- Extract vehicle number from free text (Hebrew / English)
- Verify vehicle in Ministry of Transport registry (data.gov.il API)
- Classify damage with a local LLM (Ollama + Qwen) into a structured DamageReport: type, location, priority
- Validate completeness — request missing details / correction
- Route to department (bodywork / tires / glass / unassigned)
- Escalate CRITICAL reports by email
- Persist message, report, and embedding
- Semantic search over past damage reports (embeddings + similarity)

## Key features

- **Free-text intake** — no forms; the message is the interface.
- **Vehicle verification** — registration numbers are checked against the official Ministry of Transport dataset before a report is accepted.
- **Structured LLM extraction** — the model returns a validated Pydantic `DamageReport` (damage type: bumper / tire / mirror / windshield; priority: LOW / MEDIUM / HIGH / CRITICAL), not free text.
- **Stateful workflow** — LangGraph with SQLite checkpointing keeps conversation state, retries, and correction flows.
- **Department routing & escalation** — deterministic routing rules by damage type, with email notification for high-priority cases.
- **Semantic search** — report embeddings (nomic-embed-text) enable similarity search over historical damage reports.

## Tech stack

- API: FastAPI, Uvicorn, Pydantic
- AI workflow: LangGraph (StateGraph + checkpointing)
- LLM: Ollama, Qwen 2.5 (local inference)
- Embeddings: nomic-embed-text
- Database: SQLite (application data + graph checkpoints), Oracle DB driver (`oracledb`)
- External data: data.gov.il — Ministry of Transport vehicle registry
- Notifications: Gmail SMTP

## API

- `GET /health` — Health check
- `POST /messages` — Submit a free-text damage message (`message_id`, `thread_id`, `message_text`)
- `GET /search` — Semantic search over stored damage reports

## Running locally

Prerequisites: Python 3.11+, Ollama running locally with the models pulled:

    ollama pull qwen2.5:1.5b
    ollama pull nomic-embed-text

Then:

    git clone https://github.com/reuvengoldberg2/vehicle_damage_ai.git
    cd vehicle_damage_ai
    python -m venv .venv
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Create a local `.env` file for email notifications (never commit it) with `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD`.

## Project structure

- `app/main.py` — FastAPI application and endpoints
- `app/graph.py` — LangGraph workflow: validation, classification, routing, escalation
- `app/ollama_client.py` — Local LLM client with structured output
- `app/embedding_client.py` — Embedding generation
- `app/vehicle_lookup.py` — Vehicle-number extraction and Ministry of Transport verification
- `app/routing.py` — Damage-type to department routing rules
- `app/database.py` — Persistence: messages, reports, embeddings, notifications
- `app/email_service.py` — Email escalation
- `app/schemas.py` — Pydantic models (DamageReport)
- `app/search.py` — Semantic similarity search

## Author

**Reuven Goldberg** — Senior Oracle & SQL Server DBA and Data Engineer, AI Engineer (Naya College).

## What I learned / Engineering highlights

- **Semantic search with embeddings** — storing report embeddings (nomic-embed-text) enables similarity search over historical damage reports, beyond simple keyword matching.
- **Stateful workflows with LangGraph** — checkpointing preserves conversation state across messages, making retries and correction flows (asking for missing details) reliable instead of stateless.
- **Structured, validated LLM output** — forcing the model into a Pydantic `DamageReport` schema turns free text into typed, validated data the rest of the system can trust.
- **Email escalation for critical cases** — deterministic routing handles the routine, while CRITICAL reports are escalated by email so urgent damage never waits in a queue.
- **Local model inference with Ollama** — running Qwen 2.5 locally keeps data on-premise, avoids per-token API costs, and still delivers the classification quality this domain needs.
