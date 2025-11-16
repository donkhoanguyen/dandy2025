"""
Relationship Analyst Agent: Computes relationship metrics and finds quest candidates
"""

from typing import List, Dict, Set
from datetime import datetime, timedelta
from shared.kg_client import KGClient


class RelationshipAnalyst:
    """Analyzes relationships and identifies quest candidates"""
    
    def __init__(self):
        self.kg_client = KGClient()
    
    def process(self, user_id: str, horizon_days: int = 14) -> Dict:
        """
        Analyze relationships and find quest candidates
        
        Args:
            user_id: User identifier
            horizon_days: Days ahead to look for events
            
        Returns:
            Dict with relationship_metrics and quest_candidates
        """
        # Find all candidates
        candidates = self.find_candidates(user_id, horizon_days)
        
        # Compute relationship strength for each candidate
        enriched_candidates = []
        for candidate in candidates:
            person_id = candidate['person_id']
            # Compute fresh relationship strength from interactions
            computed_strength = self.compute_relationship_strength(user_id, person_id)
            
            # Update candidate with computed strength
            candidate['relationship_strength'] = computed_strength
            enriched_candidates.append(candidate)
        
        return {
            "relationship_metrics": {
                "total_candidates": len(enriched_candidates),
                "computed_at": datetime.now().isoformat()
            },
            "quest_candidates": enriched_candidates
        }
    
    def compute_relationship_strength(self, user_id: str, person_id: str) -> float:
        """
        Compute relationship strength with time decay from interactions
        
        Formula:
        - interaction_score = 1.0 + (sentiment * 0.5) + (0.5 if outgoing else 0)
        - decay_factor(d) = 1 / (1 + d / 7) where d is age in days
        - relationship_strength = sum(interaction_score * decay_factor(age_in_days))
        """
        query = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})
        MATCH (person:Actor {actor_id: $person_id, kind: "person"})
        MATCH (i:Interaction)-[:INVOLVES]->(user)
        MATCH (i)-[:INVOLVES]->(person)
        WHERE i.timestamp IS NOT NULL
        WITH i, 
             duration.between(i.timestamp, datetime()).days AS age_days,
             COALESCE(i.sentiment, 0.0) AS sentiment,
             COALESCE(i.direction, 'mixed') AS direction
        WITH age_days,
             sentiment,
             direction,
             // Calculate interaction score
             1.0 + (sentiment * 0.5) + 
             CASE WHEN direction = 'outgoing' THEN 0.5 ELSE 0 END AS interaction_score,
             // Calculate decay factor: 1 / (1 + d / 7)
             CASE WHEN age_days >= 0 THEN 1.0 / (1.0 + (toFloat(age_days) / 7.0)) ELSE 0.0 END AS decay_factor
        WITH sum(interaction_score * decay_factor) AS relationship_strength
        RETURN COALESCE(relationship_strength, 0.0) AS relationship_strength
        """
        
        try:
            results = self.kg_client.execute_query(query, {
                "user_id": user_id,
                "person_id": person_id
            })
            
            if results and len(results) > 0:
                strength = results[0].get('relationship_strength', 0.0)
                # The formula can produce values > 1.0, so we normalize
                # But we'll keep the raw value for now and let QuestGenerator handle normalization
                return float(strength) if strength else 0.0
            return 0.0
        except Exception as e:
            print(f"Error computing relationship strength for {person_id}: {e}")
            import traceback
            traceback.print_exc()
        return 0.0
    
    def find_candidates(self, user_id: str, horizon_days: int) -> List[Dict]:
        """
        Find people who need quests using multiple criteria:
        1. People with next_touchpoint_due_at <= now()
        2. People with upcoming events in horizon
        3. People with open tasks
        4. People with stale relationships (last_interaction > ideal_cadence_days)
        
        Returns deduplicated list of candidates with metadata
        """
        now = datetime.now()
        horizon_date = now + timedelta(days=horizon_days)
        
        candidates_by_person: Dict[str, Dict] = {}
        
        # Query 1: People with next_touchpoint_due_at <= now() (past due)
        query1 = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor {kind: "person"})
        WHERE rel.next_touchpoint_due_at IS NOT NULL
          AND rel.next_touchpoint_due_at <= datetime()
        RETURN person.actor_id AS person_id,
               person.name AS name,
               rel.relationship_type AS relationship_type,
               rel.strength AS strength,
               rel.last_interaction_at AS last_interaction_at,
               rel.ideal_cadence_days AS ideal_cadence_days,
               rel.next_touchpoint_due_at AS next_touchpoint_due_at
        """
        
        results1 = self.kg_client.execute_query(query1, {"user_id": user_id})
        for r in results1:
            person_id = r['person_id']
            if person_id not in candidates_by_person:
                candidates_by_person[person_id] = {
                    'person_id': person_id,
                    'name': r.get('name'),
                    'relationship_type': r.get('relationship_type'),
                    'relationship_strength': r.get('strength', 0.0),
                    'last_interaction_at': r.get('last_interaction_at'),
                    'ideal_cadence_days': r.get('ideal_cadence_days'),
                    'next_touchpoint_due_at': r.get('next_touchpoint_due_at'),
                    'upcoming_events': [],
                    'open_tasks': [],
                    'reasons': []
                }
            candidates_by_person[person_id]['reasons'].append("Next touchpoint is past due")
        
        # Query 2: People with upcoming events in horizon
        query2 = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor {kind: "person"})
        MATCH (event:Event)-[:RELATES_TO]->(person)
        WHERE event.date >= datetime() 
          AND event.date <= $horizon_date
        RETURN person.actor_id AS person_id,
               person.name AS name,
               rel.relationship_type AS relationship_type,
               rel.strength AS strength,
               rel.last_interaction_at AS last_interaction_at,
               rel.ideal_cadence_days AS ideal_cadence_days,
               collect({
                   event_id: event.event_id,
                   type: event.type,
                   title: event.title,
                   date: event.date,
                   location: event.location
               }) AS events
        """
        
        results2 = self.kg_client.execute_query(query2, {
            "user_id": user_id,
            "horizon_date": horizon_date
        })
        for r in results2:
            person_id = r['person_id']
            if person_id not in candidates_by_person:
                candidates_by_person[person_id] = {
                    'person_id': person_id,
                    'name': r.get('name'),
                    'relationship_type': r.get('relationship_type'),
                    'relationship_strength': r.get('strength', 0.0),
                    'last_interaction_at': r.get('last_interaction_at'),
                    'ideal_cadence_days': r.get('ideal_cadence_days'),
                    'next_touchpoint_due_at': None,
                    'upcoming_events': [],
                    'open_tasks': [],
                    'reasons': []
                }
            # Add events
            events = r.get('events', [])
            candidates_by_person[person_id]['upcoming_events'].extend(events)
            if events:
                candidates_by_person[person_id]['reasons'].append(f"Has {len(events)} upcoming event(s) in horizon")
        
        # Query 3: People with open tasks
        query3 = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:OWES_TASK]->(task:Task)
        WHERE task.status = 'open'
        OPTIONAL MATCH (task)-[:RELATES_TO]->(person:Actor {kind: "person"})
        WHERE person IS NOT NULL
        OPTIONAL MATCH (user)-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person)
        RETURN person.actor_id AS person_id,
               person.name AS name,
               COALESCE(rel.relationship_type, 'other') AS relationship_type,
               COALESCE(rel.strength, 0.0) AS strength,
               rel.last_interaction_at AS last_interaction_at,
               rel.ideal_cadence_days AS ideal_cadence_days,
               collect({
                   task_id: task.task_id,
                   description: task.description,
                   due_date: task.due_date,
                   status: task.status
               }) AS tasks
        """
        
        results3 = self.kg_client.execute_query(query3, {"user_id": user_id})
        for r in results3:
            person_id = r.get('person_id')
            if not person_id:
                continue
            if person_id not in candidates_by_person:
                candidates_by_person[person_id] = {
                    'person_id': person_id,
                    'name': r.get('name'),
                    'relationship_type': r.get('relationship_type'),
                    'relationship_strength': r.get('strength', 0.0),
                    'last_interaction_at': r.get('last_interaction_at'),
                    'ideal_cadence_days': r.get('ideal_cadence_days'),
                    'next_touchpoint_due_at': None,
                    'upcoming_events': [],
                    'open_tasks': [],
                    'reasons': []
                }
            # Add tasks
            tasks = r.get('tasks', [])
            candidates_by_person[person_id]['open_tasks'].extend(tasks)
            if tasks:
                candidates_by_person[person_id]['reasons'].append(f"Has {len(tasks)} open task(s)")
        
        # Query 4: People with stale relationships (last_interaction > ideal_cadence_days)
        query4 = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor {kind: "person"})
        WHERE rel.last_interaction_at IS NOT NULL
          AND rel.ideal_cadence_days IS NOT NULL
        WITH person, rel, duration.between(rel.last_interaction_at, datetime()).days AS days_since_last_interaction
        WHERE days_since_last_interaction > rel.ideal_cadence_days
        RETURN person.actor_id AS person_id,
               person.name AS name,
               rel.relationship_type AS relationship_type,
               rel.strength AS strength,
               rel.last_interaction_at AS last_interaction_at,
               rel.ideal_cadence_days AS ideal_cadence_days,
               days_since_last_interaction
        """
        
        results4 = self.kg_client.execute_query(query4, {"user_id": user_id})
        for r in results4:
            person_id = r['person_id']
            if person_id not in candidates_by_person:
                candidates_by_person[person_id] = {
                    'person_id': person_id,
                    'name': r.get('name'),
                    'relationship_type': r.get('relationship_type'),
                    'relationship_strength': r.get('strength', 0.0),
                    'last_interaction_at': r.get('last_interaction_at'),
                    'ideal_cadence_days': r.get('ideal_cadence_days'),
                    'next_touchpoint_due_at': None,
                    'upcoming_events': [],
                    'open_tasks': [],
                    'reasons': []
                }
            days_since = r.get('days_since_last_interaction', 0)
            ideal_cadence = r.get('ideal_cadence_days', 0)
            candidates_by_person[person_id]['reasons'].append(
                f"Stale relationship: {days_since} days since last interaction (ideal: {ideal_cadence} days)"
            )
        
        # Convert to list and add combined reason
        candidates = []
        for person_id, candidate in candidates_by_person.items():
            # Combine all reasons into a single reason string
            candidate['reason'] = "; ".join(candidate['reasons'])
            # Remove the reasons list
            del candidate['reasons']
            candidates.append(candidate)
        
        return candidates
