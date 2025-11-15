# 09. API Design

**Previous:** [Quest Generation](08-quest-generation.md) | **Next:** [Implementation](10-implementation.md)

---

## API Design (Backend)

We want simple endpoints to:

- Create memories (Locket-style: photo or text),
- Generate quests (triggers Relationship Analyst → Quest Generator → Message Coach),
- Inspect people.

---

## `/memories` (POST) - Locket-Style Memory Creation

**Primary endpoint for creating memories. Accepts either a photo or text, just like Locket app.**

**Request (Form-data):**
- `user_id` (required, text)
- `image` (optional, file) - Photo/screenshot to create memory from
- `text` (optional, text) - Text note to create memory from
- Exactly one of `image` or `text` must be provided

**Flow:**
1. **INGESTION AGENT**: 
   - If photo: OCR → extracts text from image
   - If text: uses text directly
   - Extracts entities using LLM
2. **MEMORY AGENT**: 
   - Stores extracted entities in Knowledge Graph
   - Creates memory record
3. Returns memory creation summary

**Response:**

```json
{
  "memory_id": "memory-1734567890.123",
  "created_at": "2025-11-15T10:00:00Z",
  "type": "photo",
  "status": "created",
  "people_created": 2,
  "tasks_created": 1,
  "events_created": 0
}
```

**Example Usage:**

```bash
# Create memory from photo (like Locket)
curl -X POST "http://localhost:8000/memories" \
  -F "user_id=user-123" \
  -F "image=@screenshot.png"

# Create memory from text (like Locket)
curl -X POST "http://localhost:8000/memories" \
  -F "user_id=user-123" \
  -F "text=Had coffee with Sarah today, she mentioned her exam next week"
```

---

## Legacy Endpoints (for backward compatibility)

### `/ingest/text` (POST)

**Request:**

```json
{
  "user_id": "user-123",
  "text": "Raw email or chat message",
  "timestamp": "2025-11-15T10:00:00Z",
  "source": "email"  // or "chat", "note"
}
```

**Note:** Use `/memories` instead for Locket-style memory creation.

### `/ingest/image` (POST, multipart)

**Request:**  
- Form-data:
  - `user_id` (text),
  - `image` (file).

**Note:** Use `/memories` instead for Locket-style memory creation.

---

## `/quests` (GET)

**Query Params:**
- `user_id`
- `horizon_days` (default: 14)
- `limit` (default: 7)

**Flow:**
1. **RELATIONSHIP ANALYST AGENT**: Query KG, compute metrics, identify candidates.
2. **QUEST GENERATOR AGENT**: Rank candidates, select top N.
3. **MESSAGE COACH AGENT**: For each quest, generate title, explanation, and suggested message.
4. Return a list of quests.

**Response:**

```json
{
  "user_id": "user-123",
  "generated_at": "2025-11-15T11:00:00Z",
  "quests": [
    {
      "person_name": "Alice",
      "quest_type": "CHECK_IN_EVENT",
      "quest_title": "Check in on Alice about her exam",
      "quest_explanation": "You last talked to Alice 20 days ago and she has an exam this Wednesday.",
      "suggested_message": "Hey Alice! Just wanted to wish you good luck on your exam this week. How's prep going?",
      "reason_metadata": {
        "last_interaction_days": 20,
        "has_upcoming_event": true,
        "relationship_strength": 0.6
      }
    }
  ]
}
```

---

## `/people` (GET)

Lists people & basic stats (queries KG directly).

**Query:**
- `user_id`

**Response:**

```json
{
  "people": [
    {
      "person_id": "person-1",
      "name": "Alice",
      "last_interaction": "2025-10-25T09:00:00Z",
      "relationship_strength": 0.6,
      "tags": ["exam", "math", "friend"]
    }
  ]
}
```

---

**Next:** [Implementation](10-implementation.md)

