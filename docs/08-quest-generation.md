# 08. Quest Generation

**Previous:** [Relationship Analysis](07-relationship-analysis.md) | **Next:** [API Design](09-api-design.md)

---

## Quest Generation Pipeline (Quest Generator Agent + Message Coach Agent)

**Pipeline B: Quest Generation (scheduled or on-demand)**

This pipeline generates "quests" for the next 1–2 weeks.

---

## Quest Types

We can categorize quests:

- `RECONNECT_WEAK_TIE`
- `CHECK_IN_EVENT`
- `FULFILL_TASK` (you promised something)
- `MENTOR_UPDATE`
- `CARE_CHECK_IN` (friend/family)
- `OPPORTUNITY_REACH_OUT` (career, shared interest)
- `GENERIC_SOCIAL_PING`

---

## Quest Selection Logic (Quest Generator Agent)

**Input**: Candidate list from Relationship Analyst Agent

**Processing**:
1. Compute a **quest priority score** for each candidate using heuristics.
2. Rank candidates by priority score.
3. Select top N (e.g., 5–10) for the next 7–14 days.
4. Categorize each quest by type (RECONNECT_WEAK_TIE, CHECK_IN_EVENT, etc.).

**Output**: Ranked list of quest candidates with metadata.

---

## Quest Priority Heuristics (Quest Generator Agent)

Pseudo:

```python
def generate_candidate_quests(user_id: str, horizon_days: int = 14) -> list:
    """
    Returns a list of candidate quests with reason metadata.
    """
    # 1. people with last_interaction older than X days
    # 2. people with upcoming events within horizon
    # 3. open tasks linked to people
    ...
```

Quest priority example:

```text
priority = 0
if has_upcoming_event: priority += 5
if has_open_task: priority += 4
if last_interaction_days > 30: priority += 3
if relationship_strength between 0.3 and 0.7: priority += 2
```

---

## Message Generation (Message Coach Agent)

**Input**: Quest candidate with person context from Quest Generator Agent

**Processing**:
- Generates quest_title (1 sentence)
- Generates quest_explanation (1–2 sentences)
- Drafts suggested_message using LLM
- Personalizes tone based on relationship type

**Output**: Complete quest object with title, explanation, and suggested message

### LLM Prompt (Message Coach Agent)

Prompt skeleton:

> You are a personal social life assistant.
> I will give you:
> - basic information about a person,
> - our last interaction,
> - any relevant event or task,
> and you will generate:
> 1. A short quest description (1 sentence),
> 2. A longer explanation (1–2 sentences),
> 3. A suggested message I can send.

> Respond as JSON:
> ```json
> {
>   "quest_title": "string",
>   "quest_explanation": "string",
>   "suggested_message": "string"
> }
> ```

**Backend interface:**

```python
def generate_quest_for_person(person_context: dict) -> dict:
    """Message Coach Agent: Uses LLM to generate quest details for a given person context."""
    ...
```

---

**Next:** [API Design](09-api-design.md) → [Implementation](10-implementation.md)

