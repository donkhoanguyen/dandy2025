# 06. Ingestion Pipeline

**Previous:** [Data Model](05-data-model.md) | **Next:** [Relationship Analysis](07-relationship-analysis.md)

---

## Ingestion Pipeline (Ingestion Agent + Memory Agent)

### Overall Flow - Locket-Style Memory Creation

**Pipeline: Create Memory (photo or text)**

1. User creates a memory via `/memories` endpoint:
   - **Option A**: Upload a photo (screenshot, image)
   - **Option B**: Write text (quick note, message)
   - Exactly one input required (like Locket app)
2. **INGESTION AGENT** processes:
   - If photo: runs OCR → extracts `text` from image.
   - If text: uses text directly.
   - Passes `text` to LLM with extraction prompt.
   - LLM returns structured JSON with:
     - people,
     - events,
     - interests,
     - tasks,
     - sentiment & timestamps (if inferable).
3. **MEMORY AGENT** processes:
   - Receives structured extraction from Ingestion Agent.
   - Upserts entities into SQL database (Person, Event, Task, Interest records).
   - Creates/updates relationships in database.
   - Creates a "memory" record linking to the original content.
4. Returns memory creation summary with extracted entities.

---

## OCR (Ingestion Agent)

**Interface (Python pseudocode)**

```python
def extract_text_from_image(image_bytes: bytes) -> str:
    """Run OCR on image_bytes and return extracted text."""
    # Implementation options:
    # - Tesseract via pytesseract
    # - Any cloud-based OCR
    ...
```

Codex can pick any implementation.

---

## LLM Extraction Prompt (Ingestion Agent)

**Goal:** Given a chunk of text, output structured JSON.

### Example Prompt (System / Instruction)

> You are an information extraction assistant.
> Input is a chat transcript, email, or note involving the user and others.
> Extract:
> - people mentioned,
> - events (with dates, if present),
> - interests/hobbies/topics,
> - tasks or promises,
> - sentiment of the interaction.

> Respond ONLY with JSON using this schema:
> ```json
> {
>   "people": [
>     {
>       "name": "string",
>       "email": "string | null",
>       "role_hint": "friend|family|colleague|mentor|recruiter|other",
>       "interaction_direction": "incoming|outgoing|mixed|unknown",
>       "last_interaction_time_hint": "string|null"
>     }
>   ],
>   "events": [
>     {
>       "title": "string",
>       "type": "exam|interview|meeting|trip|social|other",
>       "date_hint": "string|null"
>     }
>   ],
>   "interests": [
>     {"label": "string"}
>   ],
>   "tasks": [
>     {
>       "description": "string",
>       "due_date_hint": "string|null",
>       "person_name": "string|null"
>     }
>   ],
>   "sentiment": {
>     "overall": -1.0
>   }
> }
> ```

**LLM Call Interface (Python - Ingestion Agent)**

```python
def extract_entities_from_text(text: str) -> dict:
    """Call LLM with extraction prompt and return parsed JSON dict."""
    ...
```

LLM errors should be handled with try/except and simple fallbacks (like empty lists).

---

## KG Upsert Logic (Memory Agent)

Given extracted JSON from Ingestion Agent, Memory Agent:

1. Normalize person names → `person_id` (e.g., `slugify(name)` + hash).
2. For each person:
   - INSERT/UPDATE Person record.
   - INSERT into `user_knows_person` if not present.
   - Optionally create `interactions` record with timestamp.
3. For each task:
   - INSERT/UPDATE Task record.
   - Link User → Task via `user_tasks` junction table.
   - If person_name given, link Task → Person via `task_people` junction table.
4. Optionally create Event/Interest/Topic records.

Skeleton:

```python
def upsert_extraction_result(user_id: str, extraction: dict, raw_text: str, timestamp: datetime):
    """Memory Agent: Upsert extracted entities into Knowledge Graph."""
    # 1. create message node (optional)
    # 2. for each person ...
    # 3. for each task ...
    ...
```

---

**Next:** [Relationship Analysis](07-relationship-analysis.md) → [Quest Generation](08-quest-generation.md)

