# 04. Ontology

**Previous:** [Agent Architecture](03-agent-architecture.md) | **Next:** [Data Model](05-data-model.md)

---

## Ontology Overview

The ontology defines the formal structure of entities, relationships, and constraints in the Knowledge Graph. This provides a clear domain model for relationship management that agents can reason about.

**Core Domain Concepts:**
- **Actors**: User (self), Person (contacts)
- **Content**: Message (communications), Task (obligations)
- **Context**: Event (time-bound occurrences), Interest (topics), Topic (conversation themes)
- **Relationships**: Social connections, interactions, associations

**Design Principles:**
- **Computed Properties**: Some properties (e.g., `relationship_strength`, `last_interaction`) are derived from relationships, not directly stored
- **Normalization**: Person names and labels are normalized to handle variations
- **Temporal Tracking**: Interactions and events are time-stamped for relationship decay calculations
- **Flexibility**: Optional properties allow gradual enrichment of the graph

---

## Entity Classes (Node Types)

### `User`
- **Description**: The account owner (the person using the system)
- **Cardinality**: Exactly one per system instance
- **Properties**:
  - `user_id: string` (required, unique, primary key)
  - `name: string` (required, non-empty)
  - `created_at: datetime` (required, auto-set on creation)
  - `goals: [string]` (optional, array of life/career goals)
- **Constraints**: 
  - `user_id` must be unique across all User nodes
  - `name` cannot be empty
- **Agent Usage**: Created by Memory Agent during initialization

### `Person`
- **Description**: Any person the user interacts with or has a relationship with
- **Cardinality**: Zero to many per User
- **Properties**:
  - `person_id: string` (required, unique, primary key) - Generated from normalized name
  - `name: string` (required, non-empty) - Display name
  - `email: string` (optional, should be unique if provided) - Normalized (lowercase)
  - `role: string` (optional, enum: "friend" | "family" | "colleague" | "mentor" | "recruiter" | "other") - Inferred or user-set
  - `last_interaction: datetime` (computed) - Derived from INTERACTED_WITH edges (max timestamp)
  - `relationship_strength: float` (computed, range: 0.0-1.0) - Calculated by Relationship Analyst Agent
  - `sentiment_avg: float` (computed, range: -1.0 to 1.0) - Average of INTERACTED_WITH sentiments
  - `tags: [string]` (optional, array of topic tags) - Extracted from conversations
  - `created_at: datetime` (required, auto-set on creation)
- **Constraints**:
  - `person_id` must be unique across all Person nodes
  - `name` cannot be empty
  - `relationship_strength` and `sentiment_avg` are computed by Relationship Analyst Agent (not directly set)
  - `person_id` is generated via: `slugify(name) + hash(email if available)` to handle name variations
- **Agent Usage**: Created/updated by Memory Agent, analyzed by Relationship Analyst Agent

### `Event`
- **Description**: Time-bound occurrences mentioned in communications
- **Cardinality**: Zero to many per Person
- **Properties**:
  - `event_id: string` (required, unique, primary key)
  - `type: string` (required, enum: "exam" | "interview" | "meeting" | "trip" | "social" | "party" | "other")
  - `title: string` (required, non-empty)
  - `date: datetime` (required) - Can represent a single point or start of range
  - `end_date: datetime` (optional) - For date ranges, must be >= `date`
  - `location: string` (optional)
  - `created_at: datetime` (required, auto-set)
- **Constraints**:
  - `event_id` must be unique
  - `date` must be a valid datetime
  - If `end_date` is provided, it must be >= `date`
- **Agent Usage**: Extracted by Ingestion Agent, linked by Memory Agent, used by Quest Generator Agent

### `Interest`
- **Description**: Topics, hobbies, or areas of interest
- **Cardinality**: Zero to many per Person (many-to-many via SHARES_INTEREST)
- **Properties**:
  - `interest_id: string` (required, unique, primary key)
  - `label: string` (required, unique, normalized) - e.g., "basketball", "deep learning", "anime"
- **Constraints**:
  - `label` must be unique (normalized: lowercase, trimmed)
  - `label` cannot be empty
- **Agent Usage**: Extracted by Ingestion Agent, linked by Memory Agent

### `Topic`
- **Description**: Generic conversation topics or themes
- **Cardinality**: Zero to many per Person (via MENTIONED_TOPIC)
- **Properties**:
  - `topic_id: string` (required, unique, primary key)
  - `label: string` (required, unique, normalized) - e.g., "internship search", "exam stress", "project X"
- **Constraints**:
  - `label` must be unique (normalized: lowercase, trimmed)
  - `label` cannot be empty
- **Agent Usage**: Extracted by Ingestion Agent, linked by Memory Agent

### `Task`
- **Description**: Promises, obligations, or follow-up actions
- **Cardinality**: Zero to many per User
- **Properties**:
  - `task_id: string` (required, unique, primary key)
  - `description: string` (required, non-empty)
  - `status: string` (required, enum: "open" | "done" | "snoozed" | "cancelled")
  - `due_date: datetime` (optional)
  - `created_at: datetime` (required, auto-set)
  - `completed_at: datetime` (optional) - Set when `status` = "done"
- **Constraints**:
  - `description` cannot be empty
  - `status` must be one of the enum values
  - If `status` = "done", `completed_at` should be set
  - Tasks with `due_date` in the past and `status` = "open" are considered overdue
- **Agent Usage**: Extracted by Ingestion Agent, created by Memory Agent, used by Quest Generator Agent

### `Message`
- **Description**: Raw communication content (email, chat, note, screenshot)
- **Cardinality**: Zero to many per User
- **Properties**:
  - `message_id: string` (required, unique, primary key)
  - `raw_text: string` (required, non-empty) - Original text or OCR result
  - `source: string` (required, enum: "email" | "screenshot" | "note" | "chat")
  - `timestamp: datetime` (required) - When the message was sent/received
  - `sentiment: float` (optional, range: -1.0 to 1.0) - Extracted by Ingestion Agent
  - `direction: string` (required, enum: "incoming" | "outgoing" | "mixed")
- **Constraints**:
  - `raw_text` cannot be empty
  - `timestamp` must be a valid datetime
- **Agent Usage**: Created by Ingestion Agent, stored by Memory Agent (optional - can use relational DB instead)

---

## Relationship Types (Edge Types)

### `(:User)-[:KNOWS]->(:Person)`
- **Description**: User has a relationship with Person
- **Cardinality**: One-to-many (one User can KNOW many Persons, but exactly one KNOWS edge per User-Person pair)
- **Properties**:
  - `since: datetime` (required) - When relationship was first established
  - `relationship_type: string` (optional, enum: "friend" | "family" | "colleague" | "mentor" | "recruiter" | "other")
- **Constraints**:
  - Exactly one KNOWS edge per User-Person pair
  - `since` must be <= current time
- **Agent Usage**: Created/updated by Memory Agent

### `(:Person)-[:INTERACTED_WITH]->(:User)`
- **Description**: Records an interaction between Person and User
- **Cardinality**: Many-to-one (many interactions per Person-User pair)
- **Properties**:
  - `timestamp: datetime` (required) - When interaction occurred
  - `channel: string` (optional, enum: "email" | "chat" | "phone" | "in-person" | "other")
  - `sentiment: float` (optional, range: -1.0 to 1.0) - Extracted by Ingestion Agent
  - `direction: string` (optional, enum: "incoming" | "outgoing")
- **Constraints**:
  - Multiple edges allowed (one per interaction)
  - `timestamp` must be <= current time
- **Agent Usage**: Created by Memory Agent, analyzed by Relationship Analyst Agent

### `(:Person)-[:SHARES_INTEREST]->(:Interest)`
- **Description**: Person has an interest in a topic
- **Cardinality**: Many-to-many
- **Properties**: None
- **Agent Usage**: Created by Memory Agent

### `(:Person)-[:MENTIONED_TOPIC]->(:Topic)`
- **Description**: Person mentioned a topic in conversation
- **Cardinality**: Many-to-many
- **Properties**:
  - `timestamp: datetime` (optional) - When topic was mentioned
- **Agent Usage**: Created by Memory Agent

### `(:Person)-[:HAS_EVENT]->(:Event)`
- **Description**: Person has an upcoming or past event
- **Cardinality**: One-to-many
- **Properties**: None
- **Agent Usage**: Created by Memory Agent, queried by Quest Generator Agent

### `(:User)-[:HAS_GOAL]->(:Topic)`
- **Description**: User has a goal related to a topic
- **Cardinality**: One-to-many (optional)
- **Properties**: None
- **Agent Usage**: Optional, can be user-set or inferred

### `(:User)-[:OWES_TASK]->(:Task)`
- **Description**: User has an obligation (task)
- **Cardinality**: One-to-many
- **Properties**: None
- **Agent Usage**: Created by Memory Agent, queried by Quest Generator Agent

### `(:Task)-[:RELATES_TO]->(:Person)`
- **Description**: Task is related to a specific Person
- **Cardinality**: Many-to-one
- **Properties**: None
- **Agent Usage**: Created by Memory Agent, queried by Quest Generator Agent

### `(:Message)-[:ABOUT_PERSON]->(:Person)`
- **Description**: Message mentions or is about a Person
- **Cardinality**: Many-to-many
- **Properties**: None
- **Agent Usage**: Created by Memory Agent

---

## Ontology Constraints & Rules

### Integrity Constraints

1. **Person-User Relationship**: Every Person must have at least one KNOWS relationship with a User
2. **Task Ownership**: Every Task must have an OWES_TASK relationship with a User
3. **Event Association**: Every Event should be linked to at least one Person via HAS_EVENT
4. **Person ID Generation**: `person_id` is generated from normalized name (slugify + hash) to handle name variations
5. **Computed Properties**: `relationship_strength`, `last_interaction`, and `sentiment_avg` are computed properties that should be recalculated by Relationship Analyst Agent

### Business Rules

1. **Relationship Strength Decay**: Relationship strength decays over time (see [Relationship Analysis](07-relationship-analysis.md))
2. **Last Interaction**: `last_interaction` is the maximum timestamp of all INTERACTED_WITH edges for a User-Person pair
3. **Sentiment Average**: `sentiment_avg` is computed from the average of all INTERACTED_WITH edge sentiments for a Person
4. **Overdue Tasks**: Tasks with `due_date` in the past and `status` = "open" should be flagged as overdue
5. **Event Horizon**: Events within the quest horizon (7–14 days) are prioritized

### Normalization Rules

1. **Person Names**: `slugify(name) + hash(email if available)`
2. **Interest/Topic Labels**: Lowercase, trimmed for deduplication
3. **Email Addresses**: Normalized (lowercase) if provided

### MVP Minimum Implementation

For Phase 1, the minimum ontology includes:
- **Entities**: `User`, `Person`, `Task`, `Message`
- **Relationships**: `:KNOWS`, `:INTERACTED_WITH`, `:OWES_TASK`, `:RELATES_TO`

Optional entities (`Event`, `Interest`, `Topic`) can be added in later phases.

---

**Next:** [Data Model](05-data-model.md) → [Ingestion Pipeline](06-ingestion-pipeline.md)

