# 03. Agent Architecture

**Previous:** [Tech Stack](02-tech-stack.md) | **Next:** [LangGraph Architecture](03a-langgraph-architecture.md) → [Ontology](04-ontology.md)

---

## Agent Pipeline Overview

The system is organized as a pipeline of specialized AI agents, each with a focused responsibility:

```
UPLOAD INPUT
    ↓
INGESTION AGENT (OCR + NER + sentiment)
    ↓
MEMORY AGENT (updates KG)
    ↓
[Knowledge Graph Updated]
    ↓
[Trigger: Scheduled or On-Demand]
    ↓
RELATIONSHIP ANALYST AGENT
    ↓
QUEST GENERATOR AGENT
    ↓
MESSAGE COACH AGENT
    ↓
APP UI (quests for next 7–14 days)
```

---

## Agent Responsibilities

### INGESTION AGENT
- **Input**: Raw text, images (screenshots), or email content
- **Processing**:
  - OCR: Extracts text from images (if applicable)
  - NER (Named Entity Recognition): Uses LLM to extract people, events, tasks, interests
  - Sentiment Analysis: Analyzes interaction sentiment
- **Output**: Structured JSON with extracted entities and metadata
- **Module**: `agents/ingestion_agent.py`
- **See:** [Ingestion Pipeline](06-ingestion-pipeline.md)

### MEMORY AGENT
- **Input**: Structured extraction results from Ingestion Agent
- **Processing**:
  - Normalizes person names → person_id
  - Upserts Person, Event, Task, Interest nodes to KG
  - Creates/updates relationships (KNOWS, INTERACTED_WITH, OWES_TASK, etc.)
  - Stores Message nodes (optional)
- **Output**: Updated Knowledge Graph state
- **Module**: `agents/memory_agent.py`
- **See:** [Ingestion Pipeline](06-ingestion-pipeline.md), [Ontology](04-ontology.md)

### RELATIONSHIP ANALYST AGENT
- **Input**: Knowledge Graph state (queries KG)
- **Processing**:
  - Computes relationship_strength with time decay
  - Calculates last_interaction timestamps
  - Identifies weakening ties (low recent interactions, moderate strength)
  - Detects upcoming events within horizon
  - Finds open tasks linked to people
- **Output**: Relationship metrics and candidate list for quests
- **Module**: `agents/relationship_analyst.py`
- **Trigger**: On-demand (when `/quests` endpoint called) or scheduled (daily)
- **See:** [Relationship Analysis](07-relationship-analysis.md)

### QUEST GENERATOR AGENT
- **Input**: Candidate list from Relationship Analyst
- **Processing**:
  - Applies priority heuristics (upcoming events, open tasks, time since interaction, relationship strength)
  - Ranks candidates by priority score
  - Selects top N (5–10) for next 7–14 days
  - Categorizes quest types (RECONNECT_WEAK_TIE, CHECK_IN_EVENT, FULFILL_TASK, etc.)
- **Output**: Ranked quest candidates with metadata
- **Module**: `agents/quest_generator.py`
- **See:** [Quest Generation](08-quest-generation.md)

### MESSAGE COACH AGENT
- **Input**: Quest candidate with person context
- **Processing**:
  - Generates quest_title (1 sentence)
  - Generates quest_explanation (1–2 sentences)
  - Drafts suggested_message using LLM
  - Personalizes tone based on relationship type
- **Output**: Complete quest object with title, explanation, and suggested message
- **Module**: `agents/message_coach.py`
- **See:** [Quest Generation](08-quest-generation.md)

---

## Agent Communication Pattern

- **Synchronous**: Ingestion → Memory (real-time, per upload)
- **Asynchronous**: Relationship Analyst → Quest Generator → Message Coach (can be scheduled or on-demand)
- **Shared State**: SQL Database serves as the shared memory between agents
- **Error Handling**: Each agent should handle errors gracefully and return structured responses

---

## LangGraph Implementation

This system uses **LangGraph** to orchestrate agents. Each agent is implemented as:
1. **Agent Class**: Core logic in `agents/` (e.g., `IngestionAgent.process()`)
2. **LangGraph Node**: Wrapper function that calls the agent class and updates state

**See:** [LangGraph Architecture](03a-langgraph-architecture.md) for detailed implementation.

---

## Implementation Notes

- Each agent should be a separate module/class for easy testing and swapping
- Agents communicate via LangGraph state, not direct function calls
- The SQL Database is the single source of truth
- Agents can be run independently for testing/debugging
- LangGraph handles state management and error propagation

---

**Next:** [LangGraph Architecture](03a-langgraph-architecture.md) → [Ontology](04-ontology.md)


