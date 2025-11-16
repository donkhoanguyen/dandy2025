"""
Quest Generator Agent: Ranks candidates and selects top quests
"""

from typing import List, Dict
from datetime import datetime, timedelta


class QuestGenerator:
    """Generates and ranks quests from candidates"""
    
    def process(self, candidates: List[Dict], limit: int = 7) -> List[Dict]:
        """
        Rank candidates and select top quests
        
        Args:
            candidates: List of candidate persons from RelationshipAnalyst
            limit: Maximum number of quests to return
            
        Returns:
            List of ranked quest candidates with quest_type, priority, and metadata
        """
        if not candidates:
            return []
        
        # Calculate priority for each candidate
        quests_with_priority = []
        for candidate in candidates:
            priority = self.calculate_priority(candidate)
            quest_type = self.categorize_quest_type(candidate)
            
            quest = {
                **candidate,  # Include all candidate metadata
                'priority': priority,
                'quest_type': quest_type
            }
            quests_with_priority.append(quest)
        
        # Sort by priority (descending)
        quests_with_priority.sort(key=lambda x: x['priority'], reverse=True)
        
        # Take top N
        top_quests = quests_with_priority[:limit]
        
        return top_quests
    
    def calculate_priority(self, candidate: Dict) -> float:
        """
        Calculate priority score for a candidate
        
        Priority rules:
        - Base priority = 0
        - If has upcoming event: +5
        - If has open task: +4
        - If last_interaction_days > 30: +3
        - If relationship_strength between 0.3 and 0.7: +2
        - If next_touchpoint_due_at is past due: +1
        """
        priority = 0.0
        
        # Check for upcoming events
        upcoming_events = candidate.get('upcoming_events', [])
        if upcoming_events and len(upcoming_events) > 0:
            priority += 5
        
        # Check for open tasks
        open_tasks = candidate.get('open_tasks', [])
        if open_tasks and len(open_tasks) > 0:
            priority += 4
        
        # Check last interaction age
        last_interaction_at = candidate.get('last_interaction_at')
        if last_interaction_at:
            days_since = self._days_since(last_interaction_at)
            if days_since and days_since > 30:
                priority += 3
        
        # Check relationship strength (moderate relationships need attention)
        relationship_strength = candidate.get('relationship_strength', 0.0)
        if relationship_strength is not None:
            strength = float(relationship_strength)
            if 0.3 <= strength <= 0.7:
                priority += 2
        
        # Check if next touchpoint is past due
        next_touchpoint_due_at = candidate.get('next_touchpoint_due_at')
        if next_touchpoint_due_at:
            if self._is_past_due(next_touchpoint_due_at):
                priority += 1
        
        return priority

    def categorize_quest_type(self, candidate: Dict) -> str:
        """
        Categorize quest type based on candidate properties
        
        Quest types:
        - CHECK_IN_EVENT — has upcoming event
        - FULFILL_TASK — has open task
        - RECONNECT_WEAK_TIE — relationship_strength 0.3-0.5, last_interaction > 60 days
        - CARE_CHECK_IN — friend/family, last_interaction > 30 days
        - MENTOR_UPDATE — mentor relationship, last_interaction > 20 days
        - OPPORTUNITY_REACH_OUT — professional, relationship_strength 0.4-0.7
        - GENERIC_SOCIAL_PING — default
        """
        # Check for upcoming events (highest priority categorization)
        upcoming_events = candidate.get('upcoming_events', [])
        if upcoming_events and len(upcoming_events) > 0:
            return "CHECK_IN_EVENT"
        
        # Check for open tasks
        open_tasks = candidate.get('open_tasks', [])
        if open_tasks and len(open_tasks) > 0:
            return "FULFILL_TASK"
        
        # Get relationship properties
        relationship_strength = candidate.get('relationship_strength', 0.0)
        relationship_type = candidate.get('relationship_type', '').lower()
        last_interaction_at = candidate.get('last_interaction_at')
        
        # Calculate days since last interaction
        days_since = None
        if last_interaction_at:
            days_since = self._days_since(last_interaction_at)
        
        # RECONNECT_WEAK_TIE: weak relationship, long time since interaction
        if relationship_strength is not None:
            strength = float(relationship_strength)
            if 0.3 <= strength <= 0.5 and days_since and days_since > 60:
                return "RECONNECT_WEAK_TIE"
        
        # MENTOR_UPDATE: mentor relationship, some time since interaction
        if relationship_type in ['mentor'] and days_since and days_since > 20:
            return "MENTOR_UPDATE"
        
        # CARE_CHECK_IN: friend/family, long time since interaction
        if relationship_type in ['friend', 'family'] and days_since and days_since > 30:
            return "CARE_CHECK_IN"
        
        # OPPORTUNITY_REACH_OUT: professional relationship, moderate strength
        if relationship_strength is not None:
            strength = float(relationship_strength)
            if relationship_type in ['colleague', 'client', 'partner', 'other']:
                if 0.4 <= strength <= 0.7:
                    return "OPPORTUNITY_REACH_OUT"
        
        # Default
        return "GENERIC_SOCIAL_PING"
    
    def _days_since(self, timestamp) -> int:
        """
        Calculate days since a timestamp
        
        Args:
            timestamp: Can be datetime object, ISO string, or Neo4j datetime
            
        Returns:
            Number of days since timestamp, or None if cannot parse
        """
        if timestamp is None:
            return None
        
        try:
            # Handle datetime object
            if isinstance(timestamp, datetime):
                delta = datetime.now() - timestamp
                return delta.days
            
            # Handle string (ISO format)
            if isinstance(timestamp, str):
                # Try parsing ISO format
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.fromisoformat(timestamp)
                delta = datetime.now() - dt
                return delta.days
            
            # Handle Neo4j datetime (dict-like with keys)
            if hasattr(timestamp, 'get'):
                # Might be a dict with year, month, day, etc.
                if 'year' in timestamp or 'Year' in timestamp:
                    # Parse Neo4j datetime structure
                    year = timestamp.get('year') or timestamp.get('Year')
                    month = timestamp.get('month') or timestamp.get('Month') or 1
                    day = timestamp.get('day') or timestamp.get('Day') or 1
                    hour = timestamp.get('hour') or timestamp.get('Hour') or 0
                    minute = timestamp.get('minute') or timestamp.get('Minute') or 0
                    second = timestamp.get('second') or timestamp.get('Second') or 0
                    
                    dt = datetime(year, month, day, hour, minute, second)
                    delta = datetime.now() - dt
                    return delta.days
            
            return None
        except Exception as e:
            print(f"Error parsing timestamp {timestamp}: {e}")
            return None
    
    def _is_past_due(self, timestamp) -> bool:
        """
        Check if a timestamp is in the past
        
        Args:
            timestamp: Can be datetime object, ISO string, or Neo4j datetime
            
        Returns:
            True if timestamp is in the past, False otherwise
        """
        if timestamp is None:
            return False
        
        try:
            # Handle datetime object
            if isinstance(timestamp, datetime):
                return timestamp < datetime.now()
            
            # Handle string (ISO format)
            if isinstance(timestamp, str):
                if 'T' in timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    dt = datetime.fromisoformat(timestamp)
                return dt < datetime.now()
            
            # Handle Neo4j datetime (dict-like)
            if hasattr(timestamp, 'get'):
                if 'year' in timestamp or 'Year' in timestamp:
                    year = timestamp.get('year') or timestamp.get('Year')
                    month = timestamp.get('month') or timestamp.get('Month') or 1
                    day = timestamp.get('day') or timestamp.get('Day') or 1
                    hour = timestamp.get('hour') or timestamp.get('Hour') or 0
                    minute = timestamp.get('minute') or timestamp.get('Minute') or 0
                    second = timestamp.get('second') or timestamp.get('Second') or 0
                    
                    dt = datetime(year, month, day, hour, minute, second)
                    return dt < datetime.now()
            
            return False
        except Exception as e:
            print(f"Error checking if timestamp is past due {timestamp}: {e}")
            return False
