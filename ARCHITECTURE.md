# System Architecture

## Overview

The system accepts two types of input (images and voice) and processes them through a unified pipeline to extract entities, generate frontend-ready forms, and store them in a knowledge graph.

## Input Paths

### Path 1: Image → Text
```
Image Upload → Vision API (gpt-4o) → Text
```

### Path 2: Voice → Text
```
Audio Upload → Whisper API (whisper-1) → Text
```

### Path 3: Direct Text
```
Text Input → Text (no conversion needed)
```

## Unified Pipeline (After Text Extraction)

Both image and voice paths converge at text extraction, then follow the same processing steps:

```
Text → Entity Extraction → Form Generation → Frontend Review → Confirmation → Knowledge Graph Storage
```

**Important**: The system uses a **two-step confirmation flow**:
1. **Extraction Phase** (`POST /memories`): Extracts entities and returns form_data for review (does NOT store in KG yet)
2. **Confirmation Phase** (`POST /memories/confirm`): User reviews/edits form, then confirms to store in KG

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Endpoint                            │
│                      POST /memories                             │
│  (Accepts: image, audio, or text + user_id)                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │   Determine Input Type                 │
        │   (image | audio | text)               │
        └───────┬───────────────┬───────────────┘
                │               │               │
        ┌───────▼──────┐  ┌─────▼──────┐  ┌────▼─────┐
        │   Image      │  │   Audio    │  │   Text   │
        │   Path       │  │   Path     │  │   Path   │
        └───────┬──────┘  └─────┬──────┘  └────┬─────┘
                │               │               │
                │               │               │
    ┌───────────▼───────────────▼───────────────▼───────────────┐
    │                                                             │
    │              STEP 1: Text Extraction                        │
    │                                                             │
    │  Image → IngestionAgent.extract_text_from_image()          │
    │         → LLMClient.extract_from_image()                   │
    │         → OpenAI Vision API (gpt-4o)                       │
    │                                                             │
    │  Audio → IngestionAgent.extract_text_from_audio()          │
    │         → LLMClient.transcribe_audio()                     │
    │         → OpenAI Whisper API (whisper-1)                   │
    │                                                             │
    │  Text  → Use directly (no conversion)                       │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   Extracted Text      │
                    └───────────┬───────────┘
                                │
                                ▼
    ┌───────────────────────────────────────────────────────────┐
    │                                                             │
    │              STEP 2: Entity Extraction                      │
    │                                                             │
    │  IngestionAgent.process(text)                              │
    │         → LLMClient.extract_entities_from_text()          │
    │         → OpenAI ChatGPT API (gpt-4o-mini)                 │
    │         → EXTRACTION_PROMPT                                │
    │                                                             │
    │  Output: {                                                  │
    │    people: [...],                                           │
    │    events: [...],                                           │
    │    tasks: [...],                                            │
    │    interests: [...],                                        │
    │    topics: [...],                                           │
    │    sentiment: {...}                                         │
    │  }                                                           │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │  Extracted Entities   │
                    └───────────┬───────────┘
                                │
                                ▼
    ┌───────────────────────────────────────────────────────────┐
    │                                                             │
    │              STEP 3: Form Generation                       │
    │                                                             │
    │  form_generator.generate_form_data(extracted_entities)     │
    │                                                             │
    │  Converts entities into frontend-ready form structure:     │
    │  - People → form fields (name, email, role)                │
    │  - Events → form fields (title, type, date, location)      │
    │  - Tasks → form fields (description, due_date, person)    │
    │  - Interests → form fields (label)                         │
    │  - Topics → form fields (label)                            │
    │  - Sentiment → form field (overall score)                  │
    │                                                             │
    │  Output: {                                                  │
    │    form_id: "...",                                          │
    │    fields: [...],                                           │
    │    metadata: {...}                                          │
    │  }                                                           │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │    Form Data          │
                    │  (for frontend)       │
                    └───────────┬───────────┘
                                │
                                ▼
    ┌───────────────────────────────────────────────────────────┐
    │                                                             │
    │              STEP 4: Return Form for Review                │
    │                                                             │
    │  POST /memories returns:                                   │
    │  {                                                          │
    │    status: "pending_review",                               │
    │    form_data: {...},                                        │
    │    raw_text: "...",                                         │
    │    memory_id: "..."                                         │
    │  }                                                          │
    │                                                             │
    │  ⚠️  Does NOT store in KG yet - waits for confirmation     │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   Frontend Display    │
                    │   Review Form         │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   User Reviews/Edits  │
                    │   Form Fields         │
                    └───────────┬───────────┘
                                │
                                ▼
    ┌───────────────────────────────────────────────────────────┐
    │                                                             │
    │              STEP 5: User Confirms                          │
    │                                                             │
    │  Frontend sends reviewed form_data to:                      │
    │  POST /memories/confirm                                    │
    │                                                             │
    │  {                                                          │
    │    user_id,                                                │
    │    memory_id,                                              │
    │    raw_text,                                               │
    │    form_data: { reviewed fields }                          │
    │  }                                                          │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │  Convert Form to      │
                    │  Entities             │
                    └───────────┬───────────┘
                                │
                                ▼
    ┌───────────────────────────────────────────────────────────┐
    │                                                             │
    │              STEP 6: Knowledge Graph Storage                 │
    │                                                             │
    │  form_data_to_entities(reviewed_form_data)                 │
    │         → Convert reviewed form back to entity structure    │
    │                                                             │
    │  MemoryAgent.process(                                      │
    │    user_id,                                                │
    │    extraction=reviewed_entities,                            │
    │    raw_text,                                               │
    │    timestamp                                               │
    │  )                                                          │
    │         → KGClient (Neo4j)                                 │
    │         → Create nodes (Person, Event, Task, etc.)         │
    │         → Create relationships                              │
    │                                                             │
    └───────────────────────────┬───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   Confirmation        │
                    │   Response            │
                    │   (status: confirmed) │
                    └───────────────────────┘
```

## Key Components

### Files Involved

1. **main.py** - API endpoints
   - `POST /memories` - Extracts entities and returns form_data (status: "pending_review")
   - `POST /memories/confirm` - Accepts reviewed form_data and stores in KG
   - Handles image, audio, and text uploads
   - Orchestrates the two-step confirmation flow

2. **ingestion/agents/ingestion_agent.py**
   - `extract_text_from_image()` - Image → Text via Vision API
   - `extract_text_from_audio()` - Audio → Text via Whisper API
   - `process()` - Text → Entities via ChatGPT API

3. **shared/llm_client.py**
   - `extract_from_image()` - OpenAI Vision API calls
   - `transcribe_audio()` - OpenAI Whisper API calls
   - `extract_entities_from_text()` - OpenAI ChatGPT API calls

4. **ingestion/form_generator.py**
   - `generate_form_data()` - Converts entities to form structure
   - `form_data_to_entities()` - Converts form data back to entities
   - Used for **both** image and voice extraction paths

5. **ingestion/agents/memory_agent.py**
   - `process()` - Stores entities in Neo4j knowledge graph

6. **shared/kg_client.py**
   - Neo4j client for knowledge graph operations

## Processing Steps

### Step 1: Text Extraction
- **Image**: Vision API extracts text and describes image content
- **Voice**: Whisper API transcribes audio to text
- **Text**: Used directly

### Step 2: Entity Extraction
- Uses ChatGPT (gpt-4o-mini) with extraction prompt
- Extracts: people, events, tasks, interests, topics, sentiment
- Same process for all input types

### Step 3: Form Generation
- Converts extracted entities into frontend-ready form structure
- Used for **both** image and voice paths
- Enables frontend to display and edit extracted data
- Returns structured form with fields, sections, and metadata

### Step 4: Return Form for Review
- `POST /memories` returns form_data with status "pending_review"
- **Does NOT store in KG yet** - waits for user confirmation
- Includes raw_text and memory_id for confirmation step

### Step 5: Frontend Review & Confirmation
- Frontend displays form for user to review/edit
- User can modify extracted entities before confirming
- Frontend sends reviewed form_data to `POST /memories/confirm`

### Step 6: Knowledge Graph Storage
- `POST /memories/confirm` converts reviewed form_data back to entities
- Stores reviewed entities in Neo4j
- Creates nodes and relationships
- Links to user_id and timestamp

## API Response Structures

### POST /memories Response (Pending Review)
```json
{
  "memory_id": "memory-...",
  "created_at": "2025-...",
  "type": "photo" | "voice" | "text",
  "status": "pending_review",
  "form_data": {
    "form_id": "...",
    "fields": [
      {
        "id": "person_0_name",
        "type": "text",
        "label": "Name",
        "value": "...",
        "section": "people",
        "required": true,
        "editable": true,
        ...
      },
      ...
    ],
    "metadata": {
      "total_fields": 10,
      "sections": ["people", "events", ...]
    }
  },
  "raw_text": "Original transcribed/extracted text..."
}
```

### POST /memories/confirm Request
```json
{
  "user_id": "user-123",
  "memory_id": "memory-...",
  "raw_text": "Original text...",
  "form_data": {
    "form_id": "...",
    "fields": [
      {
        "id": "person_0_name",
        "type": "text",
        "value": "Reviewed/edited value..."
      },
      ...
    ]
  }
}
```

### POST /memories/confirm Response
```json
{
  "memory_id": "memory-...",
  "status": "confirmed",
  "confirmed_at": "2025-...",
  "people_created": 2,
  "events_created": 1,
  "tasks_created": 0,
  ...
}
```

## Two-Step Confirmation Flow

The system implements a **two-step confirmation process**:

1. **Extraction Phase** (`POST /memories`):
   - Extracts text from image/voice/text
   - Extracts entities using LLM
   - Generates form_data
   - Returns form_data with status "pending_review"
   - **Does NOT store in KG yet**

2. **Confirmation Phase** (`POST /memories/confirm`):
   - Frontend displays form for user review
   - User can edit extracted entities
   - Frontend sends reviewed form_data
   - Backend converts form_data back to entities
   - Stores reviewed entities in Neo4j KG

## Differences from Previous Architecture

1. **Two-Step Flow**: Extraction and storage are now separate steps
2. **User Review**: Form pops up in frontend for user to review/edit before storage
3. **Form Generator Integration**: Used for both image and voice paths
4. **Unified Processing**: Both paths follow identical steps after text extraction
5. **Frontend Integration**: Form data ready for display and editing

## Benefits

- **User Control**: Users can review and edit extracted data before it's stored
- **Data Quality**: Reduces errors by allowing manual correction
- **Consistency**: Same form structure for all input types
- **Flexibility**: Frontend can allow users to review and edit extracted data before final storage
- **Unified Pipeline**: Single code path after text extraction simplifies maintenance

