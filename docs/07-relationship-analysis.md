# 07. Relationship Analysis

**Previous:** [Ingestion Pipeline](06-ingestion-pipeline.md) | **Next:** [Quest Generation](08-quest-generation.md)

---

## Relationship Analysis (Relationship Analyst Agent)

The Relationship Analyst Agent computes relationship metrics and identifies quest candidates.

---

## Interaction Model

For each `INTERACTED_WITH` edge we can store:

- `timestamp`
- `channel` (email, chat, etc.)
- `sentiment`
- `direction` (incoming/outgoing)

### Strength Heuristic (MVP-simple)

```text
interaction_score = base + sentiment_bonus + direction_bonus

base = 1.0
sentiment_bonus = sentiment * 0.5  # sentiment between -1 and 1
direction_bonus = 0.5 if outgoing else 0
```

### Relationship Strength

```text
relationship_strength = sum(
    interaction_score * decay_factor(age_in_days)
)

decay_factor(d) = 1 / (1 + d / 7)
```

Codex can implement this either:
- on-the-fly via Cypher query, or
- precomputed and stored as `Person.relationship_strength`.

---

## Last Interaction

`last_interaction = max(timestamp of INTERACTED_WITH edges for that user-person pair)`.

---

## Candidate Identification (Relationship Analyst Agent)

The Relationship Analyst Agent identifies quest candidates by querying the KG:

1. **People with weakening ties**: Low recent interactions but moderate relationship strength
2. **People with upcoming events**: Events within the quest horizon (7–14 days)
3. **People with open tasks**: Tasks linked to people that are still open
4. **People with long gaps**: Last interaction > 30 days

**Output**: List of candidate persons with metadata (relationship_strength, last_interaction, upcoming_events, open_tasks).

---

**Next:** [Quest Generation](08-quest-generation.md) → [API Design](09-api-design.md)

