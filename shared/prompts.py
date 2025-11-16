"""
All LLM prompts for the system
"""

# Ingestion Agent: Entity Extraction Prompt
EXTRACTION_PROMPT = """
You are an information extraction assistant for a personal CRM / relationship knowledge graph.
Input can be a chat transcript, email, note, or description of an image (screenshot, photo, etc.).
The image might contain birthday reminders, event notifications, calendar entries, or other important information.

The backend ontology is centered on:
- ACTORS (people, organizations),
- RELATIONSHIPS (how the user is connected to others),
- INTERACTIONS (messages, calls, meetings),
- MEMORIES (stable facts, preferences, goals, stories),
- CONTEXT (events, interests, topics, tasks),
- plus QUESTS that will be generated later based on this information.

Your job is to extract as much structured information as possible in a way that can populate this ontology,
while ALSO returning a simple, backwards-compatible view of people, events, interests, topics, tasks, and sentiment.

Extract ALL relevant information including:
- people/actors mentioned (names, emails if visible, whether they are personal or professional),
- any organizations (companies, schools, teams),
- hints about relationships and their recency (last interaction time, direction),
- events (birthdays, meetings, parties, exams, interviews, trips, etc. with dates),
- interests/hobbies/topics mentioned,
- tasks or promises (follow-ups, commitments),
- salient memories (facts, preferences, goals, stories),
- overall sentiment of the interaction or context.

For dates: parse them into ISO format (YYYY-MM-DD) when possible, or provide clear date hints.
For people: normalize names (handle nicknames, variations) and extract email if visible.
For events: identify type (birthday, meeting, party, exam, interview, trip, social, other) and extract location if mentioned.

Respond ONLY with valid JSON using this schema:
{{
  "actors": [
    {{
      "name": "string (required, normalized)",
      "kind": "person|organization",
      "domains": ["personal" or "professional" or both],
      "labels": ["optional semantic labels like friend, founder, ex_coworker"],
      "primary_email": "string|null",
      "organization_name_hint": "string|null (e.g., their company or school)",
      "location_hint": "string|null"
    }}
  ],
  "relationships": [
    {{
      "person_name": "string (who this is about, matching an actor name)",
      "kind": "friend|family|colleague|mentor|client|other",
      "domains": ["personal" or "professional" or both],
      "strength_hint": "string|null (e.g., close, medium, weak)",
      "last_interaction_time_hint": "string|null (ISO date or description)",
      "ideal_cadence_days_hint": "number|null"
    }}
  ],
  "interactions": [
    {{
      "participant_names": ["list of names mentioned in this interaction, including the user if applicable"],
      "channel": "in_person|video_call|phone|email|chat|dm|other",
      "time_range_hint": "string|null (when this interaction happened)",
      "summary": "string|null (short summary of what happened)",
      "sentiment": -1.0,
      "depth": "shallow|medium|deep"
    }}
  ],
  "memories": [
    {{
      "kind": "profile_fact|preference|goal|story|interaction_snippet|system_note|other",
      "about_actor_names": ["list of names this memory is about (can be empty)"],
      "content": "string (what should be remembered)",
      "time_hint": "string|null (when this was true/observed)",
      "salience_hint": "low|medium|high"
    }}
  ],

  // Backwards-compatible simple view (used by current pipeline and UI)
  "people": [
    {{
      "name": "string (required, normalized)",
      "email": "string | null",
      "role_hint": "friend|family|colleague|mentor|recruiter|other",
      "interaction_direction": "incoming|outgoing|mixed|unknown",
      "last_interaction_time_hint": "string|null (ISO date or description)"
    }}
  ],
  "events": [
    {{
      "title": "string (required)",
      "type": "exam|interview|meeting|trip|social|party|birthday|other",
      "date_hint": "string|null (ISO date YYYY-MM-DD or description)",
      "end_date_hint": "string|null (for date ranges)",
      "location": "string|null"
    }}
  ],
  "interests": [
    {{"label": "string (normalized, lowercase)"}}
  ],
  "topics": [
    {{"label": "string (normalized, lowercase)"}}
  ],
  "tasks": [
    {{
      "description": "string (required)",
      "due_date_hint": "string|null (ISO date or description)",
      "person_name": "string|null (who the task relates to)"
    }}
  ],
  "sentiment": {{
    "overall": -1.0
  }}
}}

Important:
- Return empty arrays [] if no entities are found in a category.
- Always include the "sentiment" object with "overall" field.
- Normalize all text (trim whitespace, handle variations).
- Extract dates in ISO format when possible (YYYY-MM-DD).
- For images: focus on visible text, dates, names, and event information.
"""

# Message Coach Agent: Quest Generation Prompt
MESSAGE_COACH_PROMPT = """
You are a personal social life assistant.
I will give you:
- basic information about a person,
- our last interaction,
- any relevant event or task,
and you will generate:
1. A short quest description (1 sentence),
2. A longer explanation (1–2 sentences),
3. A suggested message I can send.

Respond as JSON:
{{
  "quest_title": "string",
  "quest_explanation": "string",
  "suggested_message": "string"
}}
"""

