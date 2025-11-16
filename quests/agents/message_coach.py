"""
Message Coach Agent: Generates quest titles, explanations, and suggested messages
"""

from typing import Dict, List, Optional
from datetime import datetime
from shared.llm_client import LLMClient
from shared.kg_client import KGClient
from shared.prompts import MESSAGE_COACH_PROMPT


class MessageCoach:
    """Generates quest content and suggested messages"""
    
    def __init__(self, user_id: Optional[str] = None):
        self.llm_client = LLMClient()
        self.kg_client = KGClient()
        self.user_id = user_id
    
    def process(self, quest_candidate: Dict, user_id: Optional[str] = None) -> Dict:
        """
        Generate quest title, explanation, and suggested message
        
        Args:
            quest_candidate: Quest candidate with person context from QuestGenerator
            
        Returns:
            Complete quest object with title, explanation, and message
        """
        person_id = quest_candidate.get('person_id')
        if not person_id:
            return {
                "quest_title": "Reach out",
                "quest_explanation": "Time to reconnect",
                "suggested_message": "Hey! How have you been?"
            }
        
        # Build rich context for LLM
        context = self._build_context(quest_candidate)
        
        # Generate personalized quest content using LLM
        try:
            quest_content = self._generate_quest_content(context, quest_candidate)
            
            # Merge with quest candidate data
            complete_quest = {
                **quest_candidate,
                **quest_content
            }
            
            return complete_quest
        except Exception as e:
            print(f"Error generating quest content: {e}")
            # Fallback to generic content
            return {
                **quest_candidate,
                "quest_title": f"Reach out to {quest_candidate.get('name', 'them')}",
                "quest_explanation": "Time to reconnect and catch up",
                "suggested_message": f"Hey {quest_candidate.get('name', 'there')}! How have you been? Would love to catch up."
            }
    
    def _build_context(self, quest_candidate: Dict) -> Dict:
        """
        Build rich context about the person for LLM
        
        Gathers:
        - Person info (name, labels, domains)
        - Last interaction summary
        - Upcoming events
        - Open tasks
        - Relevant memories (top 2-3 by salience)
        """
        person_id = quest_candidate.get('person_id')
        context = {
            "person_name": quest_candidate.get('name', 'Unknown'),
            "relationship_type": quest_candidate.get('relationship_type', 'other'),
            "relationship_strength": quest_candidate.get('relationship_strength', 0.0),
            "last_interaction_at": quest_candidate.get('last_interaction_at'),
            "quest_type": quest_candidate.get('quest_type', 'GENERIC_SOCIAL_PING'),
            "upcoming_events": quest_candidate.get('upcoming_events', []),
            "open_tasks": quest_candidate.get('open_tasks', []),
            "reason": quest_candidate.get('reason', ''),
            "memories": [],
            "last_interaction_summary": None
        }
        
        # Get person details
        person_query = """
        MATCH (p:Actor {actor_id: $person_id, kind: "person"})
        RETURN p.name, p.labels, p.domains, p.primary_email
        """
        person_results = self.kg_client.execute_query(person_query, {"person_id": person_id})
        if person_results:
            person_data = person_results[0]
            context["person_labels"] = person_data.get('p.labels', [])
            context["person_domains"] = person_data.get('p.domains', [])
            context["person_email"] = person_data.get('p.primary_email')
        
        # Get top memories about this person (by salience)
        memories_query = """
        MATCH (m:Memory)-[:ABOUT_ACTOR]->(p:Actor {actor_id: $person_id})
        WHERE m.salience_score IS NOT NULL
        RETURN m.kind, m.content, m.salience_score
        ORDER BY m.salience_score DESC
        LIMIT 3
        """
        memories_results = self.kg_client.execute_query(memories_query, {"person_id": person_id})
        context["memories"] = [
            {
                "kind": m.get('m.kind'),
                "content": m.get('m.content')
            }
            for m in memories_results
        ]
        
        # Get last interaction summary
        # Try to get user_id from quest_candidate, instance variable, or parameter
        user_id = quest_candidate.get('user_id') or self.user_id
        
        if user_id:
            last_interaction_query = """
            MATCH (user:Actor {actor_id: $user_id, kind: "user"})
            MATCH (person:Actor {actor_id: $person_id, kind: "person"})
            MATCH (i:Interaction)-[:INVOLVES]->(user)
            MATCH (i)-[:INVOLVES]->(person)
            WHERE i.timestamp IS NOT NULL
            RETURN i.summary, i.channel, i.sentiment, i.timestamp, i.direction
            ORDER BY i.timestamp DESC
            LIMIT 1
            """
            interaction_results = self.kg_client.execute_query(
                last_interaction_query, 
                {"user_id": user_id, "person_id": person_id}
            )
            if interaction_results:
                interaction = interaction_results[0]
                context["last_interaction_summary"] = {
                    "summary": interaction.get('i.summary'),
                    "channel": interaction.get('i.channel'),
                    "sentiment": interaction.get('i.sentiment'),
                    "timestamp": interaction.get('i.timestamp'),
                    "direction": interaction.get('i.direction')
                }
        
        return context
    
    def _generate_quest_content(self, context: Dict, quest_candidate: Dict) -> Dict:
        """
        Generate quest title, explanation, and suggested message using LLM
        
        Uses enhanced prompt to generate specific, actionable suggestions
        """
        # Build enhanced prompt with context
        prompt = self._build_prompt(context, quest_candidate)
        
        # Call LLM with JSON response format
        response = self.llm_client.call_json(
            prompt=prompt,
            system_prompt=MESSAGE_COACH_PROMPT
        )
        
        return {
            "quest_title": response.get("quest_title", ""),
            "quest_explanation": response.get("quest_explanation", ""),
            "suggested_message": response.get("suggested_message", "")
        }

    def _build_prompt(self, context: Dict, quest_candidate: Dict) -> str:
        """
        Build detailed prompt with all context for LLM
        """
        person_name = context.get("person_name", "this person")
        relationship_type = context.get("relationship_type", "other")
        quest_type = context.get("quest_type", "GENERIC_SOCIAL_PING")
        
        # Build person description
        person_desc = f"**Person:** {person_name}"
        if context.get("person_labels"):
            person_desc += f"\n**Labels:** {', '.join(context.get('person_labels', []))}"
        if context.get("person_domains"):
            person_desc += f"\n**Context:** {', '.join(context.get('person_domains', []))}"
        person_desc += f"\n**Relationship:** {relationship_type}"
        
        # Add relationship strength context
        strength = context.get("relationship_strength", 0.0)
        if strength:
            if strength >= 0.8:
                person_desc += " (very close)"
            elif strength >= 0.6:
                person_desc += " (close)"
            elif strength >= 0.4:
                person_desc += " (moderate)"
            else:
                person_desc += " (weak tie)"
        
        # Add last interaction info
        last_interaction = context.get("last_interaction_summary")
        interaction_info = ""
        if last_interaction:
            summary = last_interaction.get("summary")
            channel = last_interaction.get("channel")
            timestamp = last_interaction.get("timestamp")
            if summary:
                interaction_info = f"\n\n**Last Interaction:** {summary}"
            if channel:
                interaction_info += f" (via {channel})"
            if timestamp:
                # Calculate days ago
                try:
                    if isinstance(timestamp, datetime):
                        days_ago = (datetime.now() - timestamp).days
                        interaction_info += f" ({days_ago} days ago)"
                except:
                    pass
        
        # Add upcoming events
        events_info = ""
        upcoming_events = context.get("upcoming_events", [])
        if upcoming_events:
            events_info = "\n\n**Upcoming Events:**"
            for event in upcoming_events:
                title = event.get("title", "Event")
                event_type = event.get("type", "")
                date = event.get("date")
                location = event.get("location")
                events_info += f"\n- {title} ({event_type})"
                if location:
                    events_info += f" at {location}"
                if date:
                    try:
                        if isinstance(date, datetime):
                            days_until = (date - datetime.now()).days
                            events_info += f" (in {days_until} days)"
                    except:
                        pass
        
        # Add open tasks
        tasks_info = ""
        open_tasks = context.get("open_tasks", [])
        if open_tasks:
            tasks_info = "\n\n**Open Tasks:**"
            for task in open_tasks:
                description = task.get("description", "Task")
                due_date = task.get("due_date")
                tasks_info += f"\n- {description}"
                if due_date:
                    try:
                        if isinstance(due_date, datetime):
                            days_until = (due_date - datetime.now()).days
                            if days_until < 0:
                                tasks_info += f" (OVERDUE by {abs(days_until)} days)"
                            else:
                                tasks_info += f" (due in {days_until} days)"
                    except:
                        pass
        
        # Add relevant memories
        memories_info = ""
        memories = context.get("memories", [])
        if memories:
            memories_info = "\n\n**Things to Remember:**"
            for memory in memories:
                kind = memory.get("kind", "")
                content = memory.get("content", "")
                memories_info += f"\n- {content}"
        
        # Add quest type context
        quest_type_info = f"\n\n**Quest Type:** {quest_type}"
        reason = context.get("reason", "")
        if reason:
            quest_type_info += f"\n**Reason:** {reason}"
        
        # Build complete prompt
        prompt = f"""Generate a personalized quest for reaching out to {person_name}.

{person_desc}{interaction_info}{events_info}{tasks_info}{memories_info}{quest_type_info}

Based on this information, generate:
1. **quest_title**: A short, specific, actionable title (1 sentence, e.g., "Wish Alice happy birthday and give her the hiking guide")
2. **quest_explanation**: A 1-2 sentence explanation of why this quest matters and what the goal is
3. **suggested_message**: A complete, ready-to-send message that is:
   - Personalized based on the relationship and context
   - Specific and actionable (mention events, tasks, or memories when relevant)
   - Appropriate tone for the relationship type ({relationship_type})
   - Natural and conversational
   - Not generic - include specific details from the context above

Make the message feel genuine and tailored to this specific person and situation."""
        
        return prompt
