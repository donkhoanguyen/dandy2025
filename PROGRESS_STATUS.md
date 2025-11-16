# Current Progress Status

## ✅ Completed

### 1. Ontology & Schema
- ✅ Updated ontology documentation (`docs/04-ontology.md`) with new expandable model
- ✅ Updated extraction prompt to support new ontology while maintaining backwards compatibility
- ✅ Neo4j schema setup script created (`scripts/setup_neo4j_schema.py`)
- ✅ All constraints and indexes created

### 2. Neo4j Integration
- ✅ Neo4j connection configured (Aura cloud)
- ✅ KGClient extended with helper methods:
  - `upsert_actor()` - Create/update actors
  - `create_relationship()` - Create relationships
  - `create_interaction()` - Create interactions
  - `create_memory()` - Create memories
  - `create_event()` - Create events
  - `create_task()` - Create tasks
- ✅ All helper methods tested and working

### 3. Ingestion Pipeline
- ✅ `MemoryAgent.process()` fully implemented
- ✅ Maps extraction results to new ontology
- ✅ Handles both new `actors` array and backwards-compatible `people` array
- ✅ Creates all node types: Actors, Relationships, Interactions, Memories, Events, Tasks, Topics, Interests
- ✅ End-to-end tested: extraction → storage → Neo4j verification ✅

### 4. API Endpoints
- ✅ `/memories` - Create memory from text/image/audio
- ✅ `/memories/confirm` - Confirm and store reviewed memory
- ✅ `/ingest/text` - Legacy text ingestion
- ✅ `/ingest/image` - Legacy image ingestion
- ⚠️ `/quests` - Stub only (returns empty array)

---

## 🚧 Next Steps (Priority Order)

### **Step 1: Quest Generation Pipeline** (HIGH PRIORITY)
This is the core feature - generating actionable quests for the user.

**What needs to be done:**

1. **RelationshipAnalyst** (`quests/agents/relationship_analyst.py`)
   - [ ] Implement `find_candidates()` - Query Neo4j for people who need quests
   - [ ] Implement `compute_relationship_strength()` - Calculate relationship strength with time decay
   - [ ] Query logic:
     - People with `next_touchpoint_due_at <= now`
     - People with upcoming events in horizon
     - People with open tasks
     - People with stale relationships (last_interaction > ideal_cadence_days)

2. **QuestGenerator** (`quests/agents/quest_generator.py`)
   - [ ] Implement `calculate_priority()` - Priority scoring heuristics
   - [ ] Implement `process()` - Rank and select top N quests
   - [ ] Priority factors:
     - Upcoming events (+5)
     - Open tasks (+4)
     - Stale relationships (+3)
     - Relationship strength in sweet spot 0.3-0.7 (+2)

3. **MessageCoach** (`quests/agents/message_coach.py`)
   - [ ] Implement `process()` - Generate quest content using LLM
   - [ ] Use `MESSAGE_COACH_PROMPT` from `shared/prompts.py`
   - [ ] Generate: quest_title, quest_explanation, suggested_message

4. **Update `/quests` endpoint** (`main.py`)
   - [ ] Wire up: RelationshipAnalyst → QuestGenerator → MessageCoach
   - [ ] Return formatted quest list

**Estimated effort:** 2-3 hours

---

### **Step 2: Form Generator Updates** (OPTIONAL - LOW PRIORITY)
Enhance the review form to show new ontology fields.

- [ ] Add organizations section
- [ ] Show relationship hints (cadence, strength)
- [ ] Show memories section
- [ ] Keep backwards compatibility

**Estimated effort:** 1 hour

---

### **Step 3: Relationship Analysis** (MEDIUM PRIORITY)
Compute relationship metrics for quest prioritization.

- [ ] Implement relationship strength calculation with time decay
- [ ] Update relationship metrics periodically
- [ ] Use for quest generation

**Estimated effort:** 1-2 hours

---

## 📊 Current System State

**Working:**
- ✅ Text/image/audio ingestion
- ✅ Entity extraction (LLM)
- ✅ Neo4j storage (all node types)
- ✅ Memory confirmation flow

**Not Working:**
- ❌ Quest generation (returns empty array)
- ❌ Relationship analysis (stub only)
- ❌ Message generation (stub only)

---

## 🎯 Recommended Next Step

**Implement Quest Generation Pipeline** - This is the core value proposition:
1. Start with `RelationshipAnalyst.find_candidates()` - Query Neo4j for people who need touchpoints
2. Then `QuestGenerator.calculate_priority()` - Score candidates
3. Then `MessageCoach.process()` - Generate quest content
4. Finally wire it all up in `/quests` endpoint

This will make the system actually useful - users can see actionable quests!

---

## 📝 Notes

- All ingestion/storage is working end-to-end
- Neo4j is properly set up and tested
- The foundation is solid - now we need to build the "output" side (quests)
- Form generator updates are nice-to-have but not blocking

