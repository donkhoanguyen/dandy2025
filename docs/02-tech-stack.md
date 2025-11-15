# 02. Tech Stack

**Previous:** [Overview](01-overview.md) | **Next:** [Agent Architecture](03-agent-architecture.md)

---

## Technology Stack (Suggested, Not Mandatory)

Codex can adapt the stack, but design assumes:

### Core Backend
- **Backend Language**: Python (FastAPI or Flask)
- **Agent Framework**: **LangGraph** (for agent orchestration and state management)
- **Database**: **SQL Database** (PostgreSQL recommended, SQLite for MVP)
- **Data Store**: All data stored in SQL database (users, people, events, tasks, messages, relationships)

### AI/ML Services
- **LLM**: OpenAI/Anthropic-compatible API, abstracted via a simple client
- **Vector / Embeddings** (optional in MVP): any provider (e.g., OpenAI embeddings)

### Processing
- **OCR**:
  - Local: Tesseract
  - Or: Cloud Vision API (if available)

### Frontend
- **Frontend**: Not strictly required. Assume a thin UI or Postman for MVP.

---

## Implementation Notes

- **LangGraph**: Use LangGraph StateGraph to orchestrate agent workflows
- **SQL Database**: Use SQLAlchemy ORM or raw SQL (psycopg2 for PostgreSQL, sqlite3 for SQLite)
- All LLM calls should be abstracted in `llm_client.py` for easy provider swapping
- Database access should be in `shared/db_client.py` (renamed from kg_client.py)
- Prompts should be in `shared/prompts.py` for easy iteration
- Agent nodes in LangGraph should map to our agent modules

---

**Next:** [Agent Architecture](03-agent-architecture.md)

