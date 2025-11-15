"""
Form Generator: Converts extracted entities into frontend-ready form structure
"""

from typing import Dict, List, Any
import uuid


def generate_form_data(extracted_entities: Dict) -> Dict[str, Any]:
    """
    Convert extracted entities into a form structure compatible with frontend forms
    
    Args:
        extracted_entities: Dict with keys: people, events, interests, topics, tasks, sentiment
        
    Returns:
        Dict with form structure containing fields array and metadata
    """
    fields: List[Dict[str, Any]] = []
    
    # People section
    people = extracted_entities.get("people", [])
    if people:
        fields.append({
            "id": "people_section",
            "type": "section",
            "label": "People",
            "collapsible": True
        })
        
        for idx, person in enumerate(people):
            person_id = f"person_{idx}"
            fields.extend([
                {
                    "id": f"{person_id}_name",
                    "type": "text",
                    "label": "Name",
                    "value": person.get("name", ""),
                    "required": True,
                    "editable": True,
                    "section": "people"
                },
                {
                    "id": f"{person_id}_email",
                    "type": "email",
                    "label": "Email",
                    "value": person.get("email", ""),
                    "required": False,
                    "editable": True,
                    "section": "people"
                },
                {
                    "id": f"{person_id}_role",
                    "type": "select",
                    "label": "Role",
                    "value": person.get("role_hint", "other"),
                    "required": False,
                    "editable": True,
                    "options": ["friend", "family", "colleague", "mentor", "recruiter", "other"],
                    "section": "people"
                }
            ])
    
    # Events section
    events = extracted_entities.get("events", [])
    if events:
        fields.append({
            "id": "events_section",
            "type": "section",
            "label": "Events",
            "collapsible": True
        })
        
        for idx, event in enumerate(events):
            event_id = f"event_{idx}"
            fields.extend([
                {
                    "id": f"{event_id}_title",
                    "type": "text",
                    "label": "Event Title",
                    "value": event.get("title", ""),
                    "required": True,
                    "editable": True,
                    "section": "events"
                },
                {
                    "id": f"{event_id}_type",
                    "type": "select",
                    "label": "Event Type",
                    "value": event.get("type", "other"),
                    "required": True,
                    "editable": True,
                    "options": ["birthday", "exam", "interview", "meeting", "trip", "social", "party", "other"],
                    "section": "events"
                },
                {
                    "id": f"{event_id}_date",
                    "type": "date",
                    "label": "Date",
                    "value": event.get("date_hint", ""),
                    "required": False,
                    "editable": True,
                    "section": "events"
                },
                {
                    "id": f"{event_id}_end_date",
                    "type": "date",
                    "label": "End Date (optional)",
                    "value": event.get("end_date_hint", ""),
                    "required": False,
                    "editable": True,
                    "section": "events"
                },
                {
                    "id": f"{event_id}_location",
                    "type": "text",
                    "label": "Location",
                    "value": event.get("location", ""),
                    "required": False,
                    "editable": True,
                    "section": "events"
                }
            ])
    
    # Tasks section
    tasks = extracted_entities.get("tasks", [])
    if tasks:
        fields.append({
            "id": "tasks_section",
            "type": "section",
            "label": "Tasks",
            "collapsible": True
        })
        
        for idx, task in enumerate(tasks):
            task_id = f"task_{idx}"
            fields.extend([
                {
                    "id": f"{task_id}_description",
                    "type": "textarea",
                    "label": "Task Description",
                    "value": task.get("description", ""),
                    "required": True,
                    "editable": True,
                    "section": "tasks"
                },
                {
                    "id": f"{task_id}_due_date",
                    "type": "date",
                    "label": "Due Date",
                    "value": task.get("due_date_hint", ""),
                    "required": False,
                    "editable": True,
                    "section": "tasks"
                },
                {
                    "id": f"{task_id}_person",
                    "type": "text",
                    "label": "Related Person",
                    "value": task.get("person_name", ""),
                    "required": False,
                    "editable": True,
                    "section": "tasks"
                }
            ])
    
    # Interests section
    interests = extracted_entities.get("interests", [])
    if interests:
        fields.append({
            "id": "interests_section",
            "type": "section",
            "label": "Interests",
            "collapsible": True
        })
        
        for idx, interest in enumerate(interests):
            interest_id = f"interest_{idx}"
            fields.append({
                "id": interest_id,
                "type": "text",
                "label": "Interest",
                "value": interest.get("label", ""),
                "required": False,
                "editable": True,
                "section": "interests"
            })
    
    # Topics section
    topics = extracted_entities.get("topics", [])
    if topics:
        fields.append({
            "id": "topics_section",
            "type": "section",
            "label": "Topics",
            "collapsible": True
        })
        
        for idx, topic in enumerate(topics):
            topic_id = f"topic_{idx}"
            fields.append({
                "id": topic_id,
                "type": "text",
                "label": "Topic",
                "value": topic.get("label", ""),
                "required": False,
                "editable": True,
                "section": "topics"
            })
    
    # Sentiment section
    sentiment = extracted_entities.get("sentiment", {})
    if sentiment:
        fields.append({
            "id": "sentiment_section",
            "type": "section",
            "label": "Sentiment",
            "collapsible": True
        })
        fields.append({
            "id": "sentiment_overall",
            "type": "range",
            "label": "Overall Sentiment",
            "value": sentiment.get("overall", 0.0),
            "required": False,
            "editable": True,
            "min": -1.0,
            "max": 1.0,
            "step": 0.1,
            "section": "sentiment"
        })
    
    return {
        "form_id": str(uuid.uuid4()),
        "fields": fields,
        "metadata": {
            "total_fields": len(fields),
            "sections": list(set(f.get("section") for f in fields if f.get("section")))
        }
    }


def form_data_to_entities(form_data: Dict[str, Any]) -> Dict:
    """
    Convert form data back to entity structure
    
    Args:
        form_data: Form data with fields array
        
    Returns:
        Dict with entity structure matching extraction format
    """
    fields = form_data.get("fields", [])
    
    # Group fields by entity index
    people_dict = {}
    events_dict = {}
    tasks_dict = {}
    interests = []
    topics = []
    sentiment = {"overall": 0.0}
    
    for field in fields:
        field_id = field.get("id", "")
        value = field.get("value", "")
        
        if field_id.startswith("person_"):
            parts = field_id.split("_")
            if len(parts) >= 3:
                idx = parts[1]
                field_name = "_".join(parts[2:])
                
                if idx not in people_dict:
                    people_dict[idx] = {}
                
                if field_name == "name":
                    people_dict[idx]["name"] = value
                elif field_name == "email":
                    people_dict[idx]["email"] = value if value else None
                elif field_name == "role":
                    people_dict[idx]["role_hint"] = value
                    
        elif field_id.startswith("event_"):
            parts = field_id.split("_")
            if len(parts) >= 3:
                idx = parts[1]
                field_name = "_".join(parts[2:])
                
                if idx not in events_dict:
                    events_dict[idx] = {}
                
                if field_name == "title":
                    events_dict[idx]["title"] = value
                elif field_name == "type":
                    events_dict[idx]["type"] = value
                elif field_name == "date":
                    events_dict[idx]["date_hint"] = value if value else None
                elif field_name == "end_date":
                    events_dict[idx]["end_date_hint"] = value if value else None
                elif field_name == "location":
                    events_dict[idx]["location"] = value if value else None
                    
        elif field_id.startswith("task_"):
            parts = field_id.split("_")
            if len(parts) >= 3:
                idx = parts[1]
                field_name = "_".join(parts[2:])
                
                if idx not in tasks_dict:
                    tasks_dict[idx] = {}
                
                if field_name == "description":
                    tasks_dict[idx]["description"] = value
                elif field_name == "due_date":
                    tasks_dict[idx]["due_date_hint"] = value if value else None
                elif field_name == "person":
                    tasks_dict[idx]["person_name"] = value if value else None
                    
        elif field_id.startswith("interest_"):
            if value and value.strip():
                interests.append({"label": value.strip()})
                
        elif field_id.startswith("topic_"):
            if value and value.strip():
                topics.append({"label": value.strip()})
                
        elif field_id == "sentiment_overall":
            try:
                sentiment["overall"] = float(value) if value else 0.0
            except (ValueError, TypeError):
                sentiment["overall"] = 0.0
    
    # Convert dicts to lists
    people = [people_dict[idx] for idx in sorted(people_dict.keys()) if people_dict[idx].get("name")]
    events = [events_dict[idx] for idx in sorted(events_dict.keys()) if events_dict[idx].get("title")]
    tasks = [tasks_dict[idx] for idx in sorted(tasks_dict.keys()) if tasks_dict[idx].get("description")]
    
    return {
        "people": people,
        "events": events,
        "tasks": tasks,
        "interests": interests,
        "topics": topics,
        "sentiment": sentiment
    }

