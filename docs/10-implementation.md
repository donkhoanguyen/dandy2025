# 10. Implementation

**Previous:** [API Design](09-api-design.md)

---

## Implementation Phases

### Phase 1 — Skeleton & Local-only

- [ ] Set up backend (FastAPI/Flask).
- [ ] Create agent module structure (`agents/` directory).
- [ ] Implement stub agents (Ingestion, Memory, Relationship Analyst, Quest Generator, Message Coach).
- [ ] Add endpoints `/ingest/text`, `/quests`, `/people`.
- [ ] Use in-memory Python dict or SQLite instead of Neo4j.
- [ ] Stub out LLM functions with fake responses.
- [ ] Stub OCR (return placeholder text).

**Goal**: End-to-end demo with fake data, demonstrating agent pipeline.

---

### Phase 2 — Real Extraction + KG

- [ ] Implement **Ingestion Agent** with actual LLM for `extract_entities_from_text`.
- [ ] Implement **Memory Agent** with Neo4j integration (`upsert_extraction_result`).
- [ ] Implement **Relationship Analyst Agent** with relationship scoring and last_interaction logic.
- [ ] Implement **Quest Generator Agent** with real heuristics.
- [ ] Implement **Message Coach Agent** with LLM for message generation.

**Goal**: Real KG-backed quest generation for text input using agent pipeline.

---

### Phase 3 — Image & Polishing

- [ ] Add OCR to **Ingestion Agent** for screenshots (`/ingest/image`).
- [ ] Improve prompts in Ingestion Agent and Message Coach Agent.
- [ ] Add basic auth if needed.
- [ ] Optional: simple front-end.
- [ ] Add agent error handling and logging.

---

## Notes for Implementation

### Agent Architecture

- **Keep agents separate**: Each agent should be in its own module (e.g., `agents/ingestion_agent.py`, `agents/memory_agent.py`).
- **Agent interfaces**: Agents communicate via structured data (dicts/JSON), not direct function calls.
- **Error handling**: Each agent should handle errors gracefully and return structured responses.

### Infrastructure

- **KG access**: Keep in a dedicated module (e.g., `kg_client.py`) to allow swapping Neo4j later.
- **LLM calls**: Keep in `llm_client.py` so the model provider is easily replaceable.
- **Prompts**: Make all prompts constants (e.g., `PROMPTS.py`) so they can be iterated on easily.

### Development Focus

- Focus on making a **demoable end-to-end path**:
  1. Ingest text → 2. Update KG (via agents) → 3. Generate quests (via agents).
- Test each agent independently before integrating.
- The Knowledge Graph is the single source of truth between agents.

This is enough for a hackathon **and** a seed for a real product.

---

**Back to:** [README](README.md)

