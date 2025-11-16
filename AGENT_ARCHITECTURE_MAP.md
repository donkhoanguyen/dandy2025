# Agent Architecture Map

## Overview

The system uses a pipeline of specialized AI agents that work together to:
1. **Ingest** memories from images, voice, or text
2. **Store** extracted entities in a Neo4j knowledge graph
3. **Analyze** relationships to identify quest candidates
4. **Generate** personalized quests with suggested messages

---

## Complete Agent Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           INPUT LAYER                                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                                 │
│  │  Image   │  │  Audio   │  │   Text   │                                 │
│  │  Upload  │  │  Upload  │  │  Input   │                                 │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                                 │
│       │             │              │                                        │
│       └─────────────┴──────────────┘                                        │
│                    │                                                         │
│                    ▼                                                         │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    INGESTION PIPELINE                                       │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  INGESTION AGENT                                                   │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ extract_text_from_image()                                    │ │    │
│  │  │   → LLMClient.extract_from_image()                           │ │    │
│  │  │   → OpenAI Vision API (gpt-4o)                               │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ extract_text_from_audio()                                    │ │    │
│  │  │   → LLMClient.transcribe_audio()                             │ │    │
│  │  │   → OpenAI Whisper API (whisper-1)                           │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ process(text)                                                │ │    │
│  │  │   → LLMClient.extract_entities_from_text()                  │ │    │
│  │  │   → OpenAI ChatGPT API (gpt-4o-mini)                        │ │    │
│  │  │   → EXTRACTION_PROMPT                                       │ │    │
│  │  │                                                              │ │    │
│  │  │ Output: {                                                    │ │    │
│  │  │   people: [...],                                            │ │    │
│  │  │   events: [...],                                            │ │    │
│  │  │   tasks: [...],                                             │ │    │
│  │  │   interests: [...],                                         │ │    │
│  │  │   topics: [...],                                            │ │    │
│  │  │   sentiment: {...},                                         │ │    │
│  │  │   actors: [...],                                            │ │    │
│  │  │   relationships: [...],                                     │ │    │
│  │  │   interactions: [...],                                      │ │    │
│  │  │   memories: [...]                                          │ │    │
│  │  │ }                                                            │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  FORM GENERATOR                                                   │    │
│  │  generate_form_data(extracted_entities)                           │    │
│  │    → Converts entities to frontend-ready form structure           │    │
│  │    → Returns form_data with fields, sections, metadata            │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  API ENDPOINT: POST /memories                                      │    │
│  │  Returns: {                                                        │    │
│  │    status: "pending_review",                                       │    │
│  │    form_data: {...},                                               │    │
│  │    raw_text: "...",                                                │    │
│  │    memory_id: "..."                                                │    │
│  │  }                                                                  │    │
│  │  ⚠️  Does NOT store in KG yet - waits for confirmation            │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  FRONTEND REVIEW                                                  │    │
│  │  User reviews/edits form fields                                  │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  API ENDPOINT: POST /memories/confirm                              │    │
│  │  Receives: reviewed form_data                                      │    │
│  │  Converts: form_data_to_entities(reviewed_form_data)               │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  MEMORY AGENT                                                      │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ process(user_id, extraction, raw_text, timestamp)            │ │    │
│  │  │                                                               │ │    │
│  │  │ Steps:                                                        │ │    │
│  │  │ 1. Ensure User node exists                                    │ │    │
│  │  │ 2. Process actors (people + organizations)                    │ │    │
│  │  │    → normalize_person_id(name, email)                         │ │    │
│  │  │    → upsert_actor()                                           │ │    │
│  │  │ 3. Create Interaction node                                    │ │    │
│  │  │ 4. Process relationships                                      │ │    │
│  │  │    → create_relationship()                                    │ │    │
│  │  │ 5. Process memories                                           │ │    │
│  │  │    → create_memory()                                          │ │    │
│  │  │ 6. Process events                                             │ │    │
│  │  │    → create_event()                                           │ │    │
│  │  │ 7. Process tasks                                               │ │    │
│  │  │    → create_task()                                            │ │    │
│  │  │ 8. Process topics & interests                                 │ │    │
│  │  │                                                               │ │    │
│  │  │ Output: Summary of created/updated entities                   │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  NEO4J KNOWLEDGE GRAPH                                            │    │
│  │  Nodes: Actor, Relationship, Interaction, Event, Task, Memory,    │    │
│  │         Topic, Interest                                            │    │
│  │  Relationships: HAS_RELATIONSHIP, WITH, INVOLVES, RELATES_TO,    │    │
│  │                 OWES_TASK, ABOUT_ACTOR, MENTIONED_TOPIC, etc.     │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    QUEST GENERATION PIPELINE                                │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  TRIGGER: GET /quests?user_id=...&horizon_days=14                 │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  RELATIONSHIP ANALYST AGENT                                        │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ process(user_id, horizon_days)                                │ │    │
│  │  │                                                               │ │    │
│  │  │ 1. find_candidates(user_id, horizon_days)                    │ │    │
│  │  │    Queries KG for:                                            │ │    │
│  │  │    - People with next_touchpoint_due_at <= now()             │ │    │
│  │  │    - People with upcoming events in horizon                   │ │    │
│  │  │    - People with open tasks                                   │ │    │
│  │  │    - People with stale relationships                          │ │    │
│  │  │                                                               │ │    │
│  │  │ 2. compute_relationship_strength(user_id, person_id)        │ │    │
│  │  │    Formula:                                                   │ │    │
│  │  │    - interaction_score = 1.0 + (sentiment * 0.5) +            │ │    │
│  │  │                          (0.5 if outgoing else 0)            │ │    │
│  │  │    - decay_factor = 1 / (1 + age_days / 7)                  │ │    │
│  │  │    - strength = sum(interaction_score * decay_factor)        │ │    │
│  │  │                                                               │ │    │
│  │  │ Output: {                                                     │ │    │
│  │  │   relationship_metrics: {...},                               │ │    │
│  │  │   quest_candidates: [                                        │ │    │
│  │  │     {                                                         │ │    │
│  │  │       person_id, name,                                       │ │    │
│  │  │       relationship_type, relationship_strength,               │ │    │
│  │  │       last_interaction_at, upcoming_events,                  │ │    │
│  │  │       open_tasks, reason                                     │ │    │
│  │  │     }, ...                                                    │ │    │
│  │  │   ]                                                           │ │    │
│  │  │ }                                                             │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  QUEST GENERATOR AGENT                                             │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ process(candidates, limit=7)                                │ │    │
│  │  │                                                               │ │    │
│  │  │ 1. calculate_priority(candidate)                             │ │    │
│  │  │    Priority rules:                                           │ │    │
│  │  │    - Base: 0                                                 │ │    │
│  │  │    - Has upcoming event: +5                                  │ │    │
│  │  │    - Has open task: +4                                       │ │    │
│  │  │    - Last interaction > 30 days: +3                          │ │    │
│  │  │    - Relationship strength 0.3-0.7: +2                       │ │    │
│  │  │    - Next touchpoint past due: +1                            │ │    │
│  │  │                                                               │ │    │
│  │  │ 2. categorize_quest_type(candidate)                          │ │    │
│  │  │    Types:                                                    │ │    │
│  │  │    - CHECK_IN_EVENT                                           │ │    │
│  │  │    - FULFILL_TASK                                             │ │    │
│  │  │    - RECONNECT_WEAK_TIE                                       │ │    │
│  │  │    - CARE_CHECK_IN                                            │ │    │
│  │  │    - MENTOR_UPDATE                                            │ │    │
│  │  │    - OPPORTUNITY_REACH_OUT                                    │ │    │
│  │  │    - GENERIC_SOCIAL_PING                                      │ │    │
│  │  │                                                               │ │    │
│  │  │ 3. Sort by priority (descending)                             │ │    │
│  │  │ 4. Take top N (limit)                                        │ │    │
│  │  │                                                               │ │    │
│  │  │ Output: Ranked quest candidates with priority and quest_type │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  MESSAGE COACH AGENT                                               │    │
│  │  ┌──────────────────────────────────────────────────────────────┐ │    │
│  │  │ process(quest_candidate, user_id)                           │ │    │
│  │  │                                                               │ │    │
│  │  │ 1. _build_context(quest_candidate)                           │ │    │
│  │  │    Gathers:                                                   │ │    │
│  │  │    - Person info (name, labels, domains)                     │ │    │
│  │  │    - Last interaction summary                                │ │    │
│  │  │    - Upcoming events                                          │ │    │
│  │  │    - Open tasks                                               │ │    │
│  │  │    - Relevant memories (top 2-3 by salience)                  │ │    │
│  │  │                                                               │ │    │
│  │  │ 2. _generate_quest_content(context, quest_candidate)         │ │    │
│  │  │    → LLMClient.call_json()                                   │ │    │
│  │  │    → MESSAGE_COACH_PROMPT                                    │ │    │
│  │  │    → Generates:                                               │ │    │
│  │  │      - quest_title (1 sentence)                               │ │    │
│  │  │      - quest_explanation (1-2 sentences)                       │ │    │
│  │  │      - suggested_message (complete, ready-to-send)            │ │    │
│  │  │                                                               │ │    │
│  │  │ Output: Complete quest with title, explanation, and message   │ │    │
│  │  └──────────────────────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  API ENDPOINT: GET /quests                                         │    │
│  │  Returns: {                                                        │    │
│  │    user_id, generated_at, horizon_days,                            │    │
│  │    quests: [                                                       │    │
│  │      {                                                             │    │
│  │        quest_id, quest_type, priority,                             │    │
│  │        quest_title, quest_explanation,                             │    │
│  │        suggested_message,                                          │    │
│  │        person: {name, actor_id},                                  │    │
│  │        reason, metadata                                            │    │
│  │      }, ...                                                        │    │
│  │    ]                                                               │    │
│  │  }                                                                  │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Agent Details

### 1. Ingestion Agent
**Location:** `ingestion/agents/ingestion_agent.py`

**Responsibilities:**
- Extract text from images using Vision API
- Transcribe audio to text using Whisper API
- Extract entities from text using LLM (people, events, tasks, interests, topics, sentiment, relationships, interactions, memories)

**Key Methods:**
- `extract_text_from_image(image_bytes)` → str
- `extract_text_from_audio(audio_bytes, filename)` → str
- `process(text)` → Dict[entities]

**Dependencies:**
- `LLMClient` (shared/llm_client.py)
- `EXTRACTION_PROMPT` (shared/prompts.py)

---

### 2. Memory Agent
**Location:** `ingestion/agents/memory_agent.py`

**Responsibilities:**
- Store extracted entities in Neo4j knowledge graph
- Normalize person names to actor_ids
- Create/update nodes: Actor, Relationship, Interaction, Event, Task, Memory, Topic, Interest
- Create relationships between nodes

**Key Methods:**
- `process(user_id, extraction, raw_text, timestamp)` → Dict[summary]
- `normalize_person_id(name, email)` → str

**Dependencies:**
- `KGClient` (shared/kg_client.py)

**Processing Steps:**
1. Ensure User node exists
2. Process actors (people + organizations) → upsert Actor nodes
3. Create Interaction node from extraction
4. Process relationships → create Relationship nodes
5. Process memories → create Memory nodes
6. Process events → create Event nodes
7. Process tasks → create Task nodes
8. Process topics & interests → create Topic/Interest nodes

---

### 3. Relationship Analyst Agent
**Location:** `quests/agents/relationship_analyst.py`

**Responsibilities:**
- Find quest candidates from knowledge graph
- Compute relationship strength with time decay
- Identify people who need attention (upcoming events, open tasks, stale relationships)

**Key Methods:**
- `process(user_id, horizon_days)` → Dict[candidates]
- `find_candidates(user_id, horizon_days)` → List[Dict]
- `compute_relationship_strength(user_id, person_id)` → float

**Dependencies:**
- `KGClient` (shared/kg_client.py)

**Candidate Criteria:**
1. People with `next_touchpoint_due_at <= now()` (past due)
2. People with upcoming events within horizon
3. People with open tasks
4. People with stale relationships (`last_interaction > ideal_cadence_days`)

**Relationship Strength Formula:**
```
interaction_score = 1.0 + (sentiment * 0.5) + (0.5 if outgoing else 0)
decay_factor = 1 / (1 + age_days / 7)
relationship_strength = sum(interaction_score * decay_factor)
```

---

### 4. Quest Generator Agent
**Location:** `quests/agents/quest_generator.py`

**Responsibilities:**
- Rank quest candidates by priority
- Categorize quest types
- Select top N quests for the horizon

**Key Methods:**
- `process(candidates, limit)` → List[Dict]
- `calculate_priority(candidate)` → float
- `categorize_quest_type(candidate)` → str

**Priority Calculation:**
- Base: 0
- Has upcoming event: +5
- Has open task: +4
- Last interaction > 30 days: +3
- Relationship strength 0.3-0.7: +2
- Next touchpoint past due: +1

**Quest Types:**
- `CHECK_IN_EVENT` - has upcoming event
- `FULFILL_TASK` - has open task
- `RECONNECT_WEAK_TIE` - weak relationship, long time since interaction
- `CARE_CHECK_IN` - friend/family, long time since interaction
- `MENTOR_UPDATE` - mentor relationship, some time since interaction
- `OPPORTUNITY_REACH_OUT` - professional, moderate strength
- `GENERIC_SOCIAL_PING` - default

---

### 5. Message Coach Agent
**Location:** `quests/agents/message_coach.py`

**Responsibilities:**
- Generate personalized quest titles
- Generate quest explanations
- Draft suggested messages using LLM

**Key Methods:**
- `process(quest_candidate, user_id)` → Dict[complete_quest]
- `_build_context(quest_candidate)` → Dict
- `_generate_quest_content(context, quest_candidate)` → Dict

**Dependencies:**
- `LLMClient` (shared/llm_client.py)
- `KGClient` (shared/kg_client.py)
- `MESSAGE_COACH_PROMPT` (shared/prompts.py)

**Context Gathering:**
- Person info (name, labels, domains)
- Last interaction summary
- Upcoming events
- Open tasks
- Relevant memories (top 2-3 by salience)

**Output:**
- `quest_title`: Short, specific, actionable (1 sentence)
- `quest_explanation`: 1-2 sentence explanation
- `suggested_message`: Complete, ready-to-send message

---

## Data Flow

### Ingestion Flow
```
Input (Image/Audio/Text)
  ↓
IngestionAgent.extract_text_from_*()
  ↓
IngestionAgent.process(text)
  ↓
generate_form_data(extracted_entities)
  ↓
POST /memories → Returns form_data (pending_review)
  ↓
Frontend Review/Edit
  ↓
POST /memories/confirm → Receives reviewed form_data
  ↓
form_data_to_entities(reviewed_form_data)
  ↓
MemoryAgent.process(user_id, extraction, raw_text, timestamp)
  ↓
Neo4j Knowledge Graph
```

### Quest Generation Flow
```
GET /quests?user_id=...&horizon_days=14
  ↓
RelationshipAnalyst.process(user_id, horizon_days)
  ↓
  ├─ find_candidates() → List[Dict]
  └─ compute_relationship_strength() → float
  ↓
QuestGenerator.process(candidates, limit)
  ↓
  ├─ calculate_priority() → float
  └─ categorize_quest_type() → str
  ↓
MessageCoach.process(quest_candidate, user_id) [for each quest]
  ↓
  ├─ _build_context() → Dict
  └─ _generate_quest_content() → Dict
  ↓
Return formatted quests
```

---

## API Endpoints

### Ingestion Endpoints
- `POST /memories` - Extract entities and return form_data (status: "pending_review")
- `POST /memories/confirm` - Store reviewed entities in KG
- `POST /ingest/text` - Legacy endpoint (direct ingestion)
- `POST /ingest/image` - Legacy endpoint (direct ingestion)

### Quest Endpoints
- `GET /quests?user_id=...&horizon_days=14&limit=7` - Generate quests

### People Endpoints
- `GET /people?user_id=...` - List all people
- `GET /people/{person_id}?user_id=...` - Get person details

---

## Shared Components

### LLMClient (`shared/llm_client.py`)
- `extract_from_image(image_bytes, prompt)` → str
- `transcribe_audio(audio_bytes, filename)` → str
- `extract_entities_from_text(text, extraction_prompt)` → Dict
- `call_json(prompt, system_prompt)` → Dict

### KGClient (`shared/kg_client.py`)
- Neo4j client for knowledge graph operations
- Methods: `upsert_actor()`, `create_relationship()`, `create_interaction()`, `create_event()`, `create_task()`, `create_memory()`, `execute_query()`

### Prompts (`shared/prompts.py`)
- `EXTRACTION_PROMPT` - For entity extraction
- `MESSAGE_COACH_PROMPT` - For message generation

---

## Knowledge Graph Schema

### Nodes
- **Actor** (kind: "user" | "person" | "organization")
- **Relationship** (relationship_type, strength, ideal_cadence_days, last_interaction_at, next_touchpoint_due_at)
- **Interaction** (timestamp, channel, sentiment, summary, direction, depth)
- **Event** (type, title, date, end_date, location)
- **Task** (description, status, due_date)
- **Memory** (kind, content, salience_score, stability)
- **Topic** (label)
- **Interest** (label)

### Relationships
- `(User)-[:HAS_RELATIONSHIP]->(Relationship)-[:WITH]->(Person)`
- `(Interaction)-[:INVOLVES]->(Actor)`
- `(Event)-[:RELATES_TO]->(Actor)`
- `(User)-[:OWES_TASK]->(Task)-[:RELATES_TO]->(Person)`
- `(Memory)-[:ABOUT_ACTOR]->(Actor)`
- `(Actor)-[:MENTIONED_TOPIC]->(Topic)`
- `(Actor)-[:SHARES_INTEREST]->(Interest)`

---

## Architecture Notes

1. **No LangGraph**: The current implementation uses direct agent calls, not LangGraph workflows (despite documentation mentioning LangGraph)

2. **Two-Step Confirmation**: Ingestion uses a two-step flow:
   - Step 1: Extract entities → return form_data (pending_review)
   - Step 2: User reviews/edits → confirm → store in KG

3. **Synchronous Processing**: All agents run synchronously in the request flow

4. **Shared State**: Neo4j knowledge graph serves as the shared state between agents

5. **Error Handling**: Each agent handles errors gracefully and returns structured responses

---

## File Structure

```
dandy2025/
├── ingestion/
│   ├── agents/
│   │   ├── ingestion_agent.py      # Ingestion Agent
│   │   └── memory_agent.py          # Memory Agent
│   ├── form_generator.py            # Form generation utilities
│   └── graph.py                     # (Not currently used - LangGraph)
│
├── quests/
│   ├── agents/
│   │   ├── relationship_analyst.py  # Relationship Analyst Agent
│   │   ├── quest_generator.py       # Quest Generator Agent
│   │   └── message_coach.py         # Message Coach Agent
│   └── graph.py                      # (Not currently used - LangGraph)
│
├── shared/
│   ├── db_client.py                 # (Not currently used)
│   ├── kg_client.py                  # Neo4j client
│   ├── llm_client.py                 # OpenAI client
│   └── prompts.py                    # LLM prompts
│
└── main.py                           # FastAPI app with endpoints
```

