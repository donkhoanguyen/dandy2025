"""
Neo4j Knowledge Graph Client
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()


class KGClient:
    """Neo4j client for Knowledge Graph operations"""
    
    def __init__(self):
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "")
        
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        """Close Neo4j driver connection"""
        self.driver.close()
    
    def execute_query(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """
        Execute a Cypher query
        
        Args:
            query: Cypher query string
            parameters: Query parameters
            
        Returns:
            List of result records as dicts
        """
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    
    def test_connection(self) -> bool:
        """Test Neo4j connection"""
        try:
            with self.driver.session() as session:
                session.run("RETURN 1")
            return True
        except Exception:
            return False
    
    def upsert_actor(self, actor_id: str, kind: str, name: str, **kwargs) -> bool:
        """
        Create or update an Actor node (User, Person, or Organization)
        
        Args:
            actor_id: Unique identifier for the actor
            kind: "user", "person", or "organization"
            name: Display name
            **kwargs: Additional properties (email, location, labels, domains, tags, etc.)
            
        Returns:
            True if successful
        """
        query = """
        MERGE (a:Actor {actor_id: $actor_id})
        SET a.kind = $kind,
            a.name = $name,
            a.created_at = coalesce(a.created_at, datetime())
        """
        
        # Add optional properties
        for key, value in kwargs.items():
            if value is not None:
                query += f", a.{key} = ${key}\n"
        
        params = {"actor_id": actor_id, "kind": kind, "name": name, **{k: v for k, v in kwargs.items() if v is not None}}
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error upserting actor {actor_id}: {e}")
            return False
    
    def create_relationship(self, user_id: str, person_id: str, relationship_id: str, 
                           relationship_type: Optional[str] = None,
                           strength: Optional[float] = None,
                           ideal_cadence_days: Optional[int] = None,
                           **kwargs) -> bool:
        """
        Create or update a Relationship between User and Person
        
        Args:
            user_id: User's actor_id
            person_id: Person's actor_id
            relationship_id: Unique identifier
            relationship_type: Type (friend, colleague, etc.)
            strength: Relationship strength (0.0-1.0)
            ideal_cadence_days: Ideal days between touchpoints
            **kwargs: Additional properties (last_interaction_at, next_touchpoint_due_at, etc.)
            
        Returns:
            True if successful
        """
        query = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})
        MATCH (person:Actor {actor_id: $person_id, kind: "person"})
        MERGE (rel:Relationship {relationship_id: $relationship_id})
        MERGE (user)-[:HAS_RELATIONSHIP]->(rel)
        MERGE (rel)-[:WITH]->(person)
        SET rel.created_at = coalesce(rel.created_at, datetime())
        """
        
        if relationship_type:
            query += ", rel.relationship_type = $relationship_type\n"
        if strength is not None:
            query += ", rel.strength = $strength\n"
        if ideal_cadence_days is not None:
            query += ", rel.ideal_cadence_days = $ideal_cadence_days\n"
        
        for key, value in kwargs.items():
            if value is not None:
                query += f", rel.{key} = ${key}\n"
        
        params = {
            "user_id": user_id,
            "person_id": person_id,
            "relationship_id": relationship_id,
            "relationship_type": relationship_type,
            "strength": strength,
            "ideal_cadence_days": ideal_cadence_days,
            **{k: v for k, v in kwargs.items() if v is not None}
        }
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error creating relationship {relationship_id}: {e}")
            return False
    
    def create_interaction(self, interaction_id: str, participant_ids: List[str],
                          timestamp: datetime, channel: Optional[str] = None,
                          sentiment: Optional[float] = None,
                          summary: Optional[str] = None, **kwargs) -> bool:
        """
        Create an Interaction node and link to participants
        
        Args:
            interaction_id: Unique identifier
            participant_ids: List of actor_ids involved
            timestamp: When interaction occurred
            channel: Channel (email, chat, phone, in-person, etc.)
            sentiment: Sentiment score (-1.0 to 1.0)
            summary: LLM-generated summary
            **kwargs: Additional properties (direction, depth, etc.)
            
        Returns:
            True if successful
        """
        query = """
        MERGE (i:Interaction {interaction_id: $interaction_id})
        SET i.timestamp = $timestamp,
            i.created_at = coalesce(i.created_at, datetime())
        """
        
        if channel:
            query += ", i.channel = $channel\n"
        if sentiment is not None:
            query += ", i.sentiment = $sentiment\n"
        if summary:
            query += ", i.summary = $summary\n"
        
        for key, value in kwargs.items():
            if value is not None:
                query += f", i.{key} = ${key}\n"
        
        # Link to participants using UNWIND for multiple participants
        if participant_ids:
            query += """
        WITH i
        UNWIND $participant_ids AS actor_id
        MATCH (a:Actor {actor_id: actor_id})
        MERGE (i)-[:INVOLVES]->(a)
        """
        
        params = {
            "interaction_id": interaction_id,
            "timestamp": timestamp,
            "channel": channel,
            "sentiment": sentiment,
            "summary": summary,
            "participant_ids": participant_ids,
            **{k: v for k, v in kwargs.items() if v is not None}
        }
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error creating interaction {interaction_id}: {e}")
            return False
    
    def create_memory(self, memory_id: str, kind: str, content: str,
                      about_actor_ids: Optional[List[str]] = None,
                      from_interaction_id: Optional[str] = None,
                      **kwargs) -> bool:
        """
        Create a Memory node and link to relevant actors/interactions
        
        Args:
            memory_id: Unique identifier
            kind: Type (profile_fact, preference, goal, story, etc.)
            content: Memory text content
            about_actor_ids: List of actor_ids this memory is about
            from_interaction_id: Interaction this memory came from
            **kwargs: Additional properties (salience_score, stability, etc.)
            
        Returns:
            True if successful
        """
        query = """
        MERGE (m:Memory {memory_id: $memory_id})
        SET m.kind = $kind,
            m.content = $content,
            m.created_at = coalesce(m.created_at, datetime())
        """
        
        for key, value in kwargs.items():
            if value is not None:
                query += f", m.{key} = ${key}\n"
        
        # Link to actors using UNWIND
        if about_actor_ids:
            query += """
        WITH m
        UNWIND $about_actor_ids AS actor_id
        MATCH (a:Actor {actor_id: actor_id})
        MERGE (m)-[:ABOUT_ACTOR]->(a)
        """
        
        # Link to interaction
        if from_interaction_id:
            query += """
        WITH m
        MATCH (i:Interaction {interaction_id: $from_interaction_id})
        MERGE (m)-[:FROM_INTERACTION]->(i)
        """
        
        params = {
            "memory_id": memory_id,
            "kind": kind,
            "content": content,
            "from_interaction_id": from_interaction_id,
            "about_actor_ids": about_actor_ids or [],
            **{k: v for k, v in kwargs.items() if v is not None}
        }
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error creating memory {memory_id}: {e}")
            return False
    
    def create_event(self, event_id: str, type: str, title: str, date: datetime,
                    end_date: Optional[datetime] = None,
                    location: Optional[str] = None,
                    linked_actor_ids: Optional[List[str]] = None) -> bool:
        """
        Create an Event node and optionally link to actors
        
        Args:
            event_id: Unique identifier
            type: Event type (exam, interview, meeting, trip, social, party, etc.)
            title: Event title
            date: Event date/time
            end_date: Optional end date
            location: Optional location
            linked_actor_ids: Actors this event is associated with
            
        Returns:
            True if successful
        """
        query = """
        MERGE (e:Event {event_id: $event_id})
        SET e.type = $type,
            e.title = $title,
            e.date = $date,
            e.created_at = coalesce(e.created_at, datetime())
        """
        
        if end_date:
            query += ", e.end_date = $end_date\n"
        if location:
            query += ", e.location = $location\n"
        
        # Link to actors using UNWIND
        if linked_actor_ids:
            query += """
        WITH e
        UNWIND $linked_actor_ids AS actor_id
        MATCH (a:Actor {actor_id: actor_id})
        MERGE (e)-[:RELATES_TO]->(a)
        """
        
        params = {
            "event_id": event_id,
            "type": type,
            "title": title,
            "date": date,
            "end_date": end_date,
            "location": location,
            "linked_actor_ids": linked_actor_ids or []
        }
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error creating event {event_id}: {e}")
            return False
    
    def create_task(self, task_id: str, user_id: str, description: str,
                   status: str = "open",
                   due_date: Optional[datetime] = None,
                   related_actor_id: Optional[str] = None) -> bool:
        """
        Create a Task node and link to User (and optionally a Person)
        
        Args:
            task_id: Unique identifier
            user_id: User's actor_id
            description: Task description
            status: Status (open, done, snoozed, cancelled)
            due_date: Optional due date
            related_actor_id: Optional person this task relates to
            
        Returns:
            True if successful
        """
        query = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})
        MERGE (t:Task {task_id: $task_id})
        MERGE (user)-[:OWES_TASK]->(t)
        SET t.description = $description,
            t.status = $status,
            t.created_at = coalesce(t.created_at, datetime())
        """
        
        if due_date:
            query += ", t.due_date = $due_date\n"
        
        # Link to related person
        if related_actor_id:
            query += """
        WITH t
        MATCH (person:Actor {actor_id: $related_actor_id, kind: "person"})
        MERGE (t)-[:RELATES_TO]->(person)
        """
        
        params = {
            "task_id": task_id,
            "user_id": user_id,
            "description": description,
            "status": status,
            "due_date": due_date,
            "related_actor_id": related_actor_id
        }
        
        try:
            self.execute_query(query, params)
            return True
        except Exception as e:
            print(f"Error creating task {task_id}: {e}")
            return False

