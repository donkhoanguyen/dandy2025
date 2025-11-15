# 01. Overview

**Previous:** [README](README.md) | **Next:** [Tech Stack](02-tech-stack.md)

---

## High-Level Overview

### Core Concept

We want an AI agent system that:
1. Takes **inputs**: emails, chat screenshots (via OCR), and plain text.
2. Uses specialized **AI agents** to:
   - extract entities (people, relationships, events, interests, obligations, sentiment),
   - store and analyze relationship data in a **Knowledge Graph (KG)** (e.g., Neo4j),
   - generate **"quests"** for the next 7–14 days:
     - e.g. "Check in on Alice about her exam", "Follow up with Jason who reviewed your resume", etc.
   - draft suggested messages.

### Design Principles

We optimize for:
- Simple, robust MVP,
- Clear separation between agent components,
- Ability to swap LLM / DB / agents later.

---

## System Flow

1. **Ingestion**: User uploads content (text, images, emails)
2. **Extraction**: Agents extract entities and relationships
3. **Storage**: Knowledge Graph stores structured data
4. **Analysis**: Agents analyze relationships and identify opportunities
5. **Generation**: Agents generate actionable quests with suggested messages
6. **Delivery**: User sees quests in UI

---

**Next:** [Tech Stack](02-tech-stack.md) → [Agent Architecture](03-agent-architecture.md)

