"""
Memory Agent: Stores extracted entities in Neo4j Knowledge Graph
"""

from typing import Dict, Optional, List
from datetime import datetime
import hashlib
import re
import uuid
from dateutil import parser as date_parser
from shared.kg_client import KGClient


class MemoryAgent:
    """Upserts entities into Neo4j Knowledge Graph"""
    
    def __init__(self):
        self.kg_client = KGClient()
    
    def process(self, user_id: str, extraction: Dict, raw_text: str, timestamp: datetime) -> Dict:
        """
        Store extracted entities in Knowledge Graph
        
        Args:
            user_id: User identifier
            extraction: Extracted entities from IngestionAgent
            raw_text: Original text
            timestamp: When the message was received
            
        Returns:
            Dict with summary of what was created/updated
        """
        summary = {
            "actors_created": 0,
            "relationships_created": 0,
            "interactions_created": 0,
            "memories_created": 0,
            "events_created": 0,
            "tasks_created": 0,
            "topics_created": 0,
            "interests_created": 0
        }
        
        try:
            # Step 1: Ensure User node exists
            self._ensure_user_exists(user_id)
            
            # Step 2: Process actors (people + organizations)
            actor_map = self._process_actors(user_id, extraction)
            summary["actors_created"] = len(actor_map)
            
            # Step 3: Create interaction (one per extraction)
            interaction_id = self._create_interaction_from_extraction(
                user_id, extraction, raw_text, timestamp, actor_map
            )
            if interaction_id:
                summary["interactions_created"] = 1
            
            # Step 4: Process relationships
            relationships_created = self._process_relationships(
                user_id, extraction, actor_map
            )
            summary["relationships_created"] = relationships_created
            
            # Step 5: Process memories
            memories_created = self._process_memories(
                extraction, actor_map, interaction_id
            )
            summary["memories_created"] = memories_created
            
            # Step 6: Process events
            events_created = self._process_events(extraction, actor_map)
            summary["events_created"] = events_created
            
            # Step 7: Process tasks
            tasks_created = self._process_tasks(user_id, extraction, actor_map)
            summary["tasks_created"] = tasks_created
            
            # Step 8: Process topics and interests (context)
            topics_created = self._process_topics(extraction, actor_map)
            interests_created = self._process_interests(extraction, actor_map)
            summary["topics_created"] = topics_created
            summary["interests_created"] = interests_created
            
            return summary
            
        except Exception as e:
            print(f"❌ [MEMORY AGENT] Error processing extraction: {e}")
            import traceback
            traceback.print_exc()
            return summary
    
    def normalize_person_id(self, name: str, email: Optional[str] = None) -> str:
        """
        Generate actor_id from name and email
        
        Args:
            name: Person's name
            email: Optional email address
            
        Returns:
            Normalized actor_id
        """
        # Slugify name
        slug = re.sub(r'[^\w\s-]', '', name.lower().strip())
        slug = re.sub(r'[-\s]+', '-', slug)
        
        # Add email hash if available
        if email:
            email_hash = hashlib.md5(email.lower().encode()).hexdigest()[:8]
            return f"{slug}-{email_hash}"
        
        return slug
    
    def _ensure_user_exists(self, user_id: str):
        """Ensure User node exists"""
        self.kg_client.upsert_actor(
            actor_id=user_id,
            kind="user",
            name=user_id  # Can be updated later with actual name
        )
    
    def _process_actors(self, user_id: str, extraction: Dict) -> Dict[str, str]:
        """
        Process actors (people + organizations) and return name -> actor_id map
        
        Returns:
            Dict mapping normalized names to actor_ids
        """
        actor_map = {}
        
        # Process new ontology actors
        actors = extraction.get("actors", [])
        for actor_data in actors:
            name = actor_data.get("name", "").strip()
            if not name:
                continue
            
            kind = actor_data.get("kind", "person")
            email = actor_data.get("primary_email")
            actor_id = self.normalize_person_id(name, email)
            
            # Upsert actor
            self.kg_client.upsert_actor(
                actor_id=actor_id,
                kind=kind,
                name=name,
                primary_email=email,
                labels=actor_data.get("labels", []),
                domains=actor_data.get("domains", []),
                location=actor_data.get("location_hint"),
                organization_name_hint=actor_data.get("organization_name_hint")
            )
            
            actor_map[name.lower()] = actor_id
            
            # If organization mentioned, create organization node too
            org_name = actor_data.get("organization_name_hint")
            if org_name and kind == "person":
                org_id = self.normalize_person_id(org_name)
                self.kg_client.upsert_actor(
                    actor_id=org_id,
                    kind="organization",
                    name=org_name
                )
        
        # Process backwards-compatible people array
        people = extraction.get("people", [])
        for person_data in people:
            name = person_data.get("name", "").strip()
            if not name or name.lower() in actor_map:
                continue  # Already processed or empty
            
            email = person_data.get("email")
            actor_id = self.normalize_person_id(name, email)
            
            # Determine domains from role_hint
            role = person_data.get("role_hint", "other")
            domains = []
            if role in ["friend", "family"]:
                domains = ["personal"]
            elif role in ["colleague", "mentor", "recruiter"]:
                domains = ["professional"]
            
            self.kg_client.upsert_actor(
                actor_id=actor_id,
                kind="person",
                name=name,
                primary_email=email,
                labels=[role] if role != "other" else [],
                domains=domains
            )
            
            actor_map[name.lower()] = actor_id
        
        return actor_map
    
    def _create_interaction_from_extraction(
        self, user_id: str, extraction: Dict, raw_text: str, 
        timestamp: datetime, actor_map: Dict[str, str]
    ) -> Optional[str]:
        """Create an Interaction node from the extraction"""
        interaction_id = f"interaction-{uuid.uuid4().hex[:12]}"
        
        # Get participants (user + all mentioned actors)
        participant_ids = [user_id]
        for name in actor_map.values():
            if name != user_id:
                participant_ids.append(name)
        
        # Get interaction data from extraction
        interactions = extraction.get("interactions", [])
        if interactions:
            # Use first interaction's data
            interaction_data = interactions[0]
            channel = interaction_data.get("channel", "other")
            sentiment = extraction.get("sentiment", {}).get("overall")
            summary = interaction_data.get("summary") or raw_text[:200]
            depth = interaction_data.get("depth", "medium")
        else:
            # Fallback: use overall sentiment and raw text
            channel = "other"
            sentiment = extraction.get("sentiment", {}).get("overall")
            summary = raw_text[:200]
            depth = "medium"
        
        # Parse channel to match our enum
        channel_map = {
            "in_person": "in-person",
            "video_call": "zoom",
            "phone": "phone",
            "email": "email",
            "chat": "chat",
            "dm": "dm"
        }
        channel = channel_map.get(channel, channel)
        
        success = self.kg_client.create_interaction(
            interaction_id=interaction_id,
            participant_ids=participant_ids,
            timestamp=timestamp,
            channel=channel,
            sentiment=sentiment,
            summary=summary,
            depth=depth
        )
        
        return interaction_id if success else None
    
    def _process_relationships(
        self, user_id: str, extraction: Dict, actor_map: Dict[str, str]
    ) -> int:
        """Process relationships and return count created"""
        count = 0
        relationships = extraction.get("relationships", [])
        
        for rel_data in relationships:
            person_name = rel_data.get("person_name", "").strip()
            if not person_name or person_name.lower() not in actor_map:
                continue
            
            person_id = actor_map[person_name.lower()]
            relationship_id = f"rel-{user_id}-{person_id}"
            
            # Parse relationship type
            rel_type = rel_data.get("kind", "other")
            
            # Parse strength hint
            strength_hint = rel_data.get("strength_hint", "")
            strength = None
            if strength_hint:
                strength_map = {"close": 0.8, "medium": 0.5, "weak": 0.3}
                strength = strength_map.get(strength_hint.lower())
            
            # Parse cadence
            cadence = rel_data.get("ideal_cadence_days_hint")
            if isinstance(cadence, str):
                try:
                    cadence = int(cadence)
                except:
                    cadence = None
            
            # Parse last interaction time
            last_interaction_hint = rel_data.get("last_interaction_time_hint")
            last_interaction_at = None
            if last_interaction_hint:
                try:
                    last_interaction_at = date_parser.parse(last_interaction_hint)
                except:
                    pass
            
            # Determine domains
            domains = rel_data.get("domains", [])
            
            success = self.kg_client.create_relationship(
                user_id=user_id,
                person_id=person_id,
                relationship_id=relationship_id,
                relationship_type=rel_type,
                strength=strength,
                ideal_cadence_days=cadence,
                last_interaction_at=last_interaction_at,
                domains=domains
            )
            
            if success:
                count += 1
        
        return count
    
    def _process_memories(
        self, extraction: Dict, actor_map: Dict[str, str], interaction_id: Optional[str]
    ) -> int:
        """Process memories and return count created"""
        count = 0
        memories = extraction.get("memories", [])
        
        for mem_data in memories:
            memory_id = f"memory-{uuid.uuid4().hex[:12]}"
            kind = mem_data.get("kind", "other")
            content = mem_data.get("content", "").strip()
            
            if not content:
                continue
            
            # Get about_actor_ids
            about_names = mem_data.get("about_actor_names", [])
            about_actor_ids = []
            for name in about_names:
                name_lower = name.strip().lower()
                if name_lower in actor_map:
                    about_actor_ids.append(actor_map[name_lower])
            
            # Parse salience
            salience_hint = mem_data.get("salience_hint", "medium")
            salience_map = {"low": 0.3, "medium": 0.6, "high": 0.9}
            salience_score = salience_map.get(salience_hint.lower(), 0.6)
            
            success = self.kg_client.create_memory(
                memory_id=memory_id,
                kind=kind,
                content=content,
                about_actor_ids=about_actor_ids,
                from_interaction_id=interaction_id,
                salience_score=salience_score,
                stability="stable"
            )
            
            if success:
                count += 1
        
        return count
    
    def _process_events(self, extraction: Dict, actor_map: Dict[str, str]) -> int:
        """Process events and return count created"""
        count = 0
        events = extraction.get("events", [])
        
        for event_data in events:
            event_id = f"event-{uuid.uuid4().hex[:12]}"
            title = event_data.get("title", "").strip()
            if not title:
                continue
            
            event_type = event_data.get("type", "other")
            location = event_data.get("location")
            
            # Parse dates
            date_hint = event_data.get("date_hint")
            date = None
            if date_hint:
                try:
                    date = date_parser.parse(date_hint)
                except:
                    pass
            
            end_date = None
            end_date_hint = event_data.get("end_date_hint")
            if end_date_hint:
                try:
                    end_date = date_parser.parse(end_date_hint)
                except:
                    pass
            
            # Link to actors mentioned in event title or description
            linked_actor_ids = []
            title_lower = title.lower()
            for name, actor_id in actor_map.items():
                if name in title_lower:
                    linked_actor_ids.append(actor_id)
            
            # Use current time as fallback for date
            if not date:
                from datetime import datetime
                date = datetime.now()
            
            success = self.kg_client.create_event(
                event_id=event_id,
                type=event_type,
                title=title,
                date=date,
                end_date=end_date,
                location=location,
                linked_actor_ids=linked_actor_ids if linked_actor_ids else None
            )
            
            if success:
                count += 1
        
        return count
    
    def _process_tasks(
        self, user_id: str, extraction: Dict, actor_map: Dict[str, str]
    ) -> int:
        """Process tasks and return count created"""
        count = 0
        tasks = extraction.get("tasks", [])
        
        for task_data in tasks:
            task_id = f"task-{uuid.uuid4().hex[:12]}"
            description = task_data.get("description", "").strip()
            if not description:
                continue
            
            # Parse due date
            due_date = None
            due_date_hint = task_data.get("due_date_hint")
            if due_date_hint:
                try:
                    due_date = date_parser.parse(due_date_hint)
                except:
                    pass
            
            # Get related person
            person_name = task_data.get("person_name", "").strip()
            related_actor_id = None
            if person_name and person_name.lower() in actor_map:
                related_actor_id = actor_map[person_name.lower()]
            
            success = self.kg_client.create_task(
                task_id=task_id,
                user_id=user_id,
                description=description,
                status="open",
                due_date=due_date,
                related_actor_id=related_actor_id
            )
            
            if success:
                count += 1
        
        return count
    
    def _process_topics(self, extraction: Dict, actor_map: Dict[str, str]) -> int:
        """Process topics and link to actors"""
        count = 0
        topics = extraction.get("topics", [])
        
        for topic_data in topics:
            label = topic_data.get("label", "").strip().lower()
            if not label:
                continue
            
            topic_id = f"topic-{hashlib.md5(label.encode()).hexdigest()[:12]}"
            
            # Create topic node (using execute_query for now, could add helper later)
            query = """
            MERGE (t:Topic {topic_id: $topic_id})
            SET t.label = $label
            """
            self.kg_client.execute_query(query, {"topic_id": topic_id, "label": label})
            
            # Link to actors mentioned in context (simplified - link to all actors for now)
            for actor_id in actor_map.values():
                link_query = """
                MATCH (t:Topic {topic_id: $topic_id})
                MATCH (a:Actor {actor_id: $actor_id})
                MERGE (a)-[:MENTIONED_TOPIC]->(t)
                """
                self.kg_client.execute_query(link_query, {"topic_id": topic_id, "actor_id": actor_id})
            
            count += 1
        
        return count
    
    def _process_interests(self, extraction: Dict, actor_map: Dict[str, str]) -> int:
        """Process interests and link to actors"""
        count = 0
        interests = extraction.get("interests", [])
        
        for interest_data in interests:
            label = interest_data.get("label", "").strip().lower()
            if not label:
                continue
            
            interest_id = f"interest-{hashlib.md5(label.encode()).hexdigest()[:12]}"
            
            # Create interest node
            query = """
            MERGE (i:Interest {interest_id: $interest_id})
            SET i.label = $label
            """
            self.kg_client.execute_query(query, {"interest_id": interest_id, "label": label})
            
            # Link to actors
            for actor_id in actor_map.values():
                link_query = """
                MATCH (i:Interest {interest_id: $interest_id})
                MATCH (a:Actor {actor_id: $actor_id})
                MERGE (a)-[:SHARES_INTEREST]->(i)
                """
                self.kg_client.execute_query(link_query, {"interest_id": interest_id, "actor_id": actor_id})
            
            count += 1
        
        return count

