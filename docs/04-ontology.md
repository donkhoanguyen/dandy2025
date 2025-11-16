# 04. Ontology

**Previous:** [Agent Architecture](03-agent-architecture.md) | **Next:** [Data Model](05-data-model.md)

---

## Ontology Overview

The ontology defines the formal structure of entities, relationships, and constraints in the Knowledge Graph. This provides a clear domain model for **personal CRM and relationship management** that agents can reason about for both **friends** and **professional contacts**.

The core is intentionally small and expandable, built around these general concepts:

- **Actors**: People and organizations (including the user themself)
- **Relationships**: How actors are connected and how those connections evolve over time
- **Interactions**: Concrete touchpoints (messages, calls, lunches, meetings, etc.)
- **Memories**: Stable or salient facts distilled from raw content (LLM‑friendly units)
- **Quests**: Actionable suggestions the system generates for the user
- **Context**: Events, interests, topics, groups, places, and time windows

**Design Principles:**
- **Single user, many relationships**: Exactly one primary `User` node per system instance, connected to many `Actor` nodes.
- **Separation of signal and raw data**: Raw content (messages, screenshots, transcripts) is processed into `Interaction` and `Memory` nodes that are easier for agents to reason about.
- **Computed relationship metrics**: Properties like `relationship_strength` and `last_interaction_at` are computed from `Interaction` and `Memory` nodes, not hand‑edited.
- **Temporal tracking**: Interactions, events, and quests are time-stamped for relationship decay, follow-up cadences, and quest horizon logic.
- **Personal + professional**: The same `Actor` and `Relationship` model supports "friend", "family", "coworker", "client", etc. via labels and domains rather than separate schemas.
- **Flexibility**: Optional properties allow gradual enrichment of the graph; agents can start with minimal fields and add more detail over time.

---

## Entity Classes (Node Types)

### `Actor` (abstract)

- **Description**: Generic person or organization participating in the user’s network.
- **Subtypes**: `User`, `Person`, `Organization`
- **Properties** (common to all subtypes):
  - `actor_id: string` (required, unique, primary key)
  - `kind: string` (required, enum: "user" | "person" | "organization")
  - `name: string` (required, non-empty)
  - `handles: [string]` (optional) – emails, usernames, phone numbers, etc.
  - `location: string` (optional) – free‑form or normalized place label
  - `timezone: string` (optional) – IANA timezone (e.g., "America/Los_Angeles")
  - `labels: [string]` (optional) – e.g., ["friend", "founder", "ex_coworker"]
  - `domains: [string]` (optional, e.g., ["personal"], ["professional"], or both)
  - `tags: [string]` (optional) – interests, skills, or custom tags
  - `created_at: datetime` (required, auto-set on creation)

### `User` (subtype of `Actor`)
- **Description**: The account owner (the person using the system)
- **Cardinality**: Exactly one per system instance
- **Properties**:
  - `actor_id: string` (required, unique, primary key) – `kind = "user"`
  - `name: string` (required, non-empty)
  - `created_at: datetime` (required, auto-set on creation)
  - `goals: [string]` (optional, array of life/career goals)
- **Constraints**: 
  - Exactly one `Actor` with `kind = "user"` per system instance
  - `name` cannot be empty
- **Agent Usage**: Created by Memory Agent during initialization

### `Person` (subtype of `Actor`)
- **Description**: Any person the user interacts with or has a relationship with
- **Cardinality**: Zero to many per User
- **Properties**:
  - `actor_id: string` (required, unique, primary key) – `kind = "person"`
  - `name: string` (required, non-empty) – display name
  - `primary_email: string` (optional, should be unique if provided, normalized lowercase)
  - `primary_handle: string` (optional) – preferred contact handle
  - `labels: [string]` (optional) – e.g., ["friend"], ["coworker"], ["friend", "founder"]
  - `domains: [string]` (optional) – e.g., ["personal"], ["professional"], or both
  - `last_interaction: datetime` (computed) – derived from interaction history
  - `relationship_strength: float` (computed, range: 0.0–1.0) – calculated by Relationship Analyst Agent
  - `sentiment_avg: float` (computed, range: -1.0 to 1.0) – average sentiment across interactions
  - `tags: [string]` (optional, array of topic tags) – extracted from conversations
  - `created_at: datetime` (required, auto-set on creation)
- **Constraints**:
  - `actor_id` must be unique across all Person nodes
  - `name` cannot be empty
  - `relationship_strength` and `sentiment_avg` are computed by Relationship Analyst Agent (not directly set)
  - `actor_id` is generated via: `slugify(name) + hash(email if available)` to handle name variations
- **Agent Usage**: Created/updated by Memory Agent, analyzed by Relationship Analyst Agent

### `Organization` (subtype of `Actor`)
- **Description**: Companies, teams, schools, or other organizations
- **Cardinality**: Zero to many per User
- **Properties**:
  - `actor_id: string` (required, unique, primary key) – `kind = "organization"`
  - `name: string` (required, non-empty)
  - `domain: string` (optional, e.g., "openai.com")
  - `industry: string` (optional)
  - `tags: [string]` (optional)
  - `created_at: datetime` (required, auto-set)
- **Agent Usage**: Optional for MVP; populated when professional data is available

### `Relationship`
- **Description**: First-class object representing a connection between the `User` and another `Actor`, or between any two actors if needed.
- **Cardinality**: One primary relationship per `(User, Person)` pair; optionally additional relationships between non‑user actors.
- **Properties**:
  - `relationship_id: string` (required, unique, primary key)
  - `kind: string` (enum: "friend" | "family" | "colleague" | "mentor" | "client" | "partner" | "other")
  - `domains: [string]` (e.g., ["personal"], ["professional"], ["personal", "professional"])
  - `strength: float` (computed, range: 0.0–1.0)
  - `trust: float` (optional, computed, range: 0.0–1.0)
  - `last_interaction_at: datetime` (computed)
  - `interaction_count: int` (computed)
  - `ideal_cadence_days: int` (optional) – target check‑in cadence
  - `next_touchpoint_due_at: datetime` (optional, computed)
  - `relationship_goal: string` (optional, e.g., "maintain", "deepen", "support", "potential_collab")
  - `notes: string` (optional) – free‑form notes about the relationship
- **Constraints**:
  - At most one primary `Relationship` per `(User, Person)` pair.
  - Computed fields (`strength`, `last_interaction_at`, `interaction_count`) should be updated by analytics agents.
- **Agent Usage**: Central object for relationship analytics and quest generation.

### `Interaction`
- **Description**: Concrete touchpoint such as a message thread, call, meeting, lunch, or comment thread.
- **Cardinality**: Many per `Relationship`.
- **Properties**:
  - `interaction_id: string` (required, unique, primary key)
  - `channel: string` (enum: "in_person" | "video_call" | "phone" | "email" | "chat" | "dm" | "other")
  - `started_at: datetime` (required)
  - `ended_at: datetime` (optional)
  - `direction: string` (enum: "incoming" | "outgoing" | "mixed" | "unknown")
  - `summary: string` (optional, LLM‑generated)
  - `sentiment: float` (optional, range: -1.0 to 1.0)
  - `depth: string` (optional, enum: "shallow" | "medium" | "deep")
  - `source_type: string` (e.g., "email", "screenshot", "note", "chat", "audio")
  - `source_id: string` (optional) – pointer into raw storage, if used
- **Constraints**:
  - `started_at` must be <= `ended_at` when `ended_at` is present.
- **Agent Usage**:
  - Created by Memory Agent from ingested content.
  - Used by Relationship Analyst Agent to compute relationship metrics.

### `Memory`
- **Description**: Distilled, LLM‑friendly fact or snippet derived from raw content or interactions. Memories are what the system recalls when generating quests.
- **Cardinality**: Many per `Actor` / `Relationship` / `Interaction`.
- **Properties**:
  - `memory_id: string` (required, unique, primary key)
  - `kind: string` (enum: "profile_fact" | "preference" | "goal" | "story" | "interaction_snippet" | "system_note" | "other")
  - `content: string` (required, non-empty) – the remembered text
  - `created_at: datetime` (required)
  - `time_hint: datetime` (optional) – when this fact was true/observed
  - `source_type: string` (e.g., "interaction", "user_note", "import")
  - `source_id: string` (optional) – reference into raw content or interaction
  - `salience_score: float` (optional) – relative importance
  - `stability: string` (enum: "ephemeral" | "stable")
- **Constraints**:
  - `content` cannot be empty.
- **Agent Usage**:
  - Generated by Memory Agent and other agents from extracted entities.
  - Queried by Quest Generator Agent to personalize quests.

### `Quest`
- **Description**: Actionable suggestion for the user (e.g., "Grab lunch with Alice", "Check in with Bob about his new job").
- **Cardinality**: Many per `User`.
- **Properties**:
  - `quest_id: string` (required, unique, primary key)
  - `type: string` (enum: "check_in" | "lunch" | "intro" | "send_resource" | "invite_event" | "other")
  - `title: string` (required, non-empty)
  - `description: string` (optional, 1–2 sentence explanation)
  - `status: string` (enum: "suggested" | "scheduled" | "completed" | "dismissed")
  - `priority: int` (optional) – relative priority (e.g., 1–5)
  - `proposed_for: datetime` (optional) – when the quest is meant to happen
  - `created_at: datetime` (required)
  - `completed_at: datetime` (optional)
- **Constraints**:
  - `title` cannot be empty.
- **Agent Usage**:
  - Created by Quest Generator Agent.
  - Consumed by frontend/mobile clients.

---

### Context Node Types

Context nodes capture the “where/what/when” around actors and interactions. They are general‑purpose and can be expanded over time.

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

