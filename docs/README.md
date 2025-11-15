# Relationship Quest Agent — Documentation

Last updated: 2025-01-15  
Author: Khoa + ChatGPT (design doc for Codex)

> **Goal:** Implement a personal + professional relationship assistant that:
> - Ingests user communications (emails, screenshots, raw text),
> - Extracts relationship signals into a **knowledge graph**, and
> - Generates **social "quests"** for the next 1–2 weeks (who to reach out to, why, and what to say).

This documentation is designed so Codex (or any coding assistant) can implement the system **without needing this chat**.

---

## Documentation Structure

### Getting Started
- **[01. Overview](01-overview.md)** - High-level concept and goals
- **[02. Tech Stack](02-tech-stack.md)** - Technology recommendations

### Architecture
- **[03. Agent Architecture](03-agent-architecture.md)** - Agent pipeline and responsibilities
- **[03a. LangGraph Architecture](03a-langgraph-architecture.md)** - LangGraph implementation details
- **[04. Ontology](04-ontology.md)** - Knowledge Graph schema and constraints
- **[05. Data Model](05-data-model.md)** - Implementation examples and Cypher queries

### Implementation Guides
- **[06. Ingestion Pipeline](06-ingestion-pipeline.md)** - Ingestion Agent + Memory Agent
- **[07. Relationship Analysis](07-relationship-analysis.md)** - Relationship Analyst Agent
- **[08. Quest Generation](08-quest-generation.md)** - Quest Generator + Message Coach Agents
- **[09. API Design](09-api-design.md)** - REST API endpoints

### Development
- **[10. Implementation](10-implementation.md)** - Phases, notes, and best practices

---

## Quick Start

1. Read **[Overview](01-overview.md)** to understand the system
2. Review **[Agent Architecture](03-agent-architecture.md)** to see the pipeline
3. Study **[Ontology](04-ontology.md)** for the data model
4. Follow **[Implementation](10-implementation.md)** phases

---

## Agent Pipeline Overview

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

See **[Agent Architecture](03-agent-architecture.md)** for details.

