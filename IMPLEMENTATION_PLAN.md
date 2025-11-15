# 24-Hour Implementation Plan

**Goal**: Working MVP with end-to-end agent pipeline

---

## Phase 1: Setup & Architecture (2-3 hours)

### Read These Docs:
- **[README.md](docs/README.md)** - Quick overview
- **[01-overview.md](docs/01-overview.md)** - Understand the system
- **[02-tech-stack.md](docs/02-tech-stack.md)** - Tech choices (LangGraph + Neo4j)
- **[03-agent-architecture.md](docs/03-agent-architecture.md)** - Agent pipeline
- **[03a-langgraph-architecture.md](docs/03a-langgraph-architecture.md)** - LangGraph implementation

### Tasks:
1. **Setup project structure** (30 min)
   ```bash
   mkdir -p ingestion/agents quests/agents shared
   touch ingestion/__init__.py
   touch ingestion/agents/__init__.py
   touch ingestion/agents/ingestion_agent.py
   touch ingestion/agents/memory_agent.py
   touch ingestion/graph.py
   touch quests/__init__.py
   touch quests/agents/__init__.py
   touch quests/agents/relationship_analyst.py
   touch quests/agents/quest_generator.py
   touch quests/agents/message_coach.py
   touch quests/graph.py
   touch shared/__init__.py
   touch shared/kg_client.py
   touch shared/llm_client.py
   touch shared/prompts.py
   touch main.py
   touch requirements.txt
   ```

2. **Install dependencies** (15 min)
   ```bash
   pip install fastapi uvicorn python-dotenv
   pip install langgraph langchain-core
   pip install sqlalchemy psycopg2-binary  # PostgreSQL
   # OR for SQLite (no additional driver needed):
   # pip install sqlalchemy
   pip install openai  # or anthropic
   ```

3. **Setup SQL Database** (20 min)
   - **Option A: SQLite** (fastest for MVP)
     - No setup needed, file-based
     - Add to `.env`: `DATABASE_URL=sqlite:///./dandy2025.db`
   - **Option B: PostgreSQL** (recommended for production)
     - Install PostgreSQL locally or use cloud service
     - Create database: `createdb dandy2025`
     - Add to `.env`: `DATABASE_URL=postgresql://user:password@localhost/dandy2025`
   - Test connection with `db_client.py` stub

4. **Create stub agents and LangGraph nodes** (1 hour)
   - Each agent should be a class with a `process()` method
   - Create LangGraph node wrappers (see 03a-langgraph-architecture.md)
   - Return structured dicts/JSON
   - Use fake data for now

5. **Setup LangGraph workflows** (30 min)
   - Create ingestion_graph.py with Ingestion → Memory flow
   - Create quest_graph.py with Analyst → Generator → Coach flow
   - Use StateGraph from LangGraph

6. **Setup FastAPI skeleton** (30 min)
   - Create `/ingest/text`, `/quests`, `/people` endpoints
   - Wire up LangGraph apps
   - Test with Postman/curl

**Milestone**: Can call endpoints and get fake responses

---

## Phase 2: Data Model & SQL Database Setup (2-3 hours)

### Read These Docs:
- **[04-ontology.md](docs/04-ontology.md)** - Complete ontology
- **[05-data-model.md](docs/05-data-model.md)** - SQL schema and examples

### Tasks:
1. **Setup SQL database client** (30 min)
   - Implement `shared/db_client.py` with SQLAlchemy
   - Create connection and session management
   - Test connection
   - Add helper methods for common operations

2. **Create SQL schema** (1 hour)
   - Write SQL CREATE TABLE statements (see docs/05-data-model.md)
   - Create all tables: users, people, events, tasks, messages, etc.
   - Create junction tables for relationships
   - Create indexes for performance
   - Run migrations or execute schema SQL

3. **Implement Memory Agent basics** (1 hour)
   - Person normalization (slugify + hash)
   - Implement SQL INSERT/UPDATE logic
   - Create user_knows_person relationships
   - Store Person, Task records
   - Test with sample data

**Milestone**: Can store and retrieve Person/Task data

---

## Phase 3: Ingestion Pipeline (3-4 hours)

### Read These Docs:
- **[06-ingestion-pipeline.md](docs/06-ingestion-pipeline.md)** - Complete ingestion flow

### Tasks:
1. **Implement Ingestion Agent** (2 hours)
   - Set up LLM client (OpenAI/Anthropic)
   - Copy extraction prompt from doc
   - Implement `extract_entities_from_text()`
   - Handle errors gracefully

2. **Complete Memory Agent** (1 hour)
   - Implement `upsert_extraction_result()`
   - Create KNOWS, INTERACTED_WITH relationships
   - Link tasks to people

3. **Wire up `/ingest/text` endpoint** (30 min)
   - Use LangGraph ingestion_app.invoke()
   - Test with real text input
   - Verify data is stored in SQL database
   - Query database to verify records

**Milestone**: Can ingest text and store entities in KG

---

## Phase 4: Relationship Analysis (2-3 hours)

### Read These Docs:
- **[07-relationship-analysis.md](docs/07-relationship-analysis.md)** - Relationship scoring

### Tasks:
1. **Implement Relationship Analyst Agent** (2 hours)
   - Compute `relationship_strength` with decay formula
   - Calculate `last_interaction`
   - Identify quest candidates (weakening ties, events, tasks)

2. **Test relationship scoring** (30 min)
   - Create test data with multiple interactions
   - Verify decay works correctly
   - Check candidate identification

**Milestone**: Can compute relationship metrics and find candidates

---

## Phase 5: Quest Generation (3-4 hours)

### Read These Docs:
- **[08-quest-generation.md](docs/08-quest-generation.md)** - Quest logic and prompts

### Tasks:
1. **Implement Quest Generator Agent** (1.5 hours)
   - Priority heuristics (upcoming events, open tasks, etc.)
   - Rank and select top N candidates
   - Categorize quest types

2. **Implement Message Coach Agent** (1.5 hours)
   - Set up LLM for message generation
   - Copy prompt from doc
   - Generate quest_title, explanation, suggested_message

3. **Wire up `/quests` endpoint** (30 min)
   - Connect Relationship Analyst → Quest Generator → Message Coach
   - Test end-to-end quest generation

**Milestone**: Can generate quests with suggested messages

---

## Phase 6: API & Testing (2-3 hours)

### Read These Docs:
- **[09-api-design.md](docs/09-api-design.md)** - All endpoints

### Tasks:
1. **Complete all API endpoints** (1 hour)
   - `/ingest/image` (stub OCR for now)
   - `/people` (list with stats)
   - Error handling

2. **End-to-end testing** (1 hour)
   - Test full pipeline: ingest → generate quests
   - Verify data flows correctly
   - Fix any bugs

3. **Add basic error handling** (30 min)
   - Try/except in agents
   - Return meaningful errors

**Milestone**: All endpoints work, can demo end-to-end

---

## Phase 7: Polish & Optional Features (2-3 hours)

### Read These Docs:
- **[10-implementation.md](docs/10-implementation.md)** - Best practices

### Tasks:
1. **Add OCR (if time)** (1 hour)
   - Install pytesseract or use cloud OCR
   - Implement `/ingest/image` properly

2. **Improve prompts** (30 min)
   - Test and refine extraction prompt
   - Test and refine message generation prompt

3. **Add logging** (30 min)
   - Log agent actions
   - Log errors

4. **Create demo data** (30 min)
   - Add sample conversations
   - Generate sample quests
   - Prepare demo

**Milestone**: Polished MVP ready for demo

---

## Time Breakdown Summary

| Phase | Time | Critical? |
|-------|------|-----------|
| 1. Setup & Architecture | 3-4h | ✅ Yes | (includes LangGraph + Neo4j setup)
| 2. Data Model & Neo4j Setup | 2-3h | ✅ Yes |
| 3. Ingestion Pipeline | 3-4h | ✅ Yes |
| 4. Relationship Analysis | 2-3h | ✅ Yes |
| 5. Quest Generation | 3-4h | ✅ Yes |
| 6. API & Testing | 2-3h | ✅ Yes |
| 7. Polish & Optional | 2-3h | ⚠️ Optional |

**Total**: 18-25 hours (leaves -1 to 6 hours buffer - prioritize critical path)

---

## Critical Path (Minimum Viable)

If running short on time, focus on:
1. Phase 1: Setup (2h)
2. Phase 2: Data Model (2h) - Use in-memory dicts
3. Phase 3: Ingestion (3h) - Real LLM extraction
4. Phase 4: Relationship Analysis (2h) - Basic scoring
5. Phase 5: Quest Generation (3h) - Real quests
6. Phase 6: API (2h) - Basic endpoints

**Total**: ~14-15 hours for working MVP (SQLite is faster to setup than Neo4j)

---

## Quick Start Commands

```bash
# 1. Setup
mkdir -p agents graphs && touch agents/__init__.py graphs/__init__.py
pip install fastapi uvicorn openai python-dotenv
pip install langgraph langchain-core neo4j

# 2. Setup SQL Database
# Option A: SQLite (fastest for MVP)
# No setup needed! Just use: DATABASE_URL=sqlite:///./dandy2025.db

# Option B: PostgreSQL
# Install: brew install postgresql (Mac) or apt-get install postgresql (Linux)
# Create DB: createdb dandy2025

# 3. Create .env
cat > .env << EOF
OPENAI_API_KEY=your_key_here
DATABASE_URL=sqlite:///./dandy2025.db
# OR for PostgreSQL:
# DATABASE_URL=postgresql://user:password@localhost/dandy2025
EOF

# 4. Run
uvicorn main:app --reload
```

---

## Tips for 24-Hour Sprint

1. **Start with stubs**: Get the LangGraph pipeline working with fake data first
2. **Test incrementally**: Test each LangGraph node as you build it
3. **Use SQLite for MVP**: Fastest setup, no server needed
4. **Copy prompts directly**: Don't spend time writing prompts, use docs
5. **Skip OCR initially**: Can add later, focus on text ingestion first
6. **Prioritize end-to-end**: Get one full LangGraph workflow working before polishing
7. **Use LangGraph visualization**: `graph.get_graph().draw_mermaid()` to see your workflow
8. **SQL quick setup**: Use SQLite for fastest local setup, migrate to PostgreSQL later

---

## Success Criteria

✅ Can ingest text and extract entities  
✅ Can store entities in knowledge graph  
✅ Can compute relationship metrics  
✅ Can generate at least 3 quests  
✅ Can see quests via API  
✅ Can demo end-to-end flow  

Good luck! 🚀

