"""
Memory Agent: Stores extracted entities in Neo4j Knowledge Graph
"""

from typing import Dict, Optional
from datetime import datetime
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
        # TODO: Implement Neo4j upsert logic
        # For now, return stub summary
        return {
            "people_created": 0,
            "tasks_created": 0,
            "events_created": 0,
            "interests_created": 0
        }
    
    def normalize_person_id(self, name: str, email: Optional[str] = None) -> str:
        """
        Generate person_id from name and email
        
        Args:
            name: Person's name
            email: Optional email address
            
        Returns:
            Normalized person_id
        """
        # TODO: Implement slugify + hash logic
        import hashlib
        import re
        
        # Slugify name
        slug = re.sub(r'[^\w\s-]', '', name.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        
        # Add email hash if available
        if email:
            email_hash = hashlib.md5(email.lower().encode()).hexdigest()[:8]
            return f"{slug}-{email_hash}"
        
        return slug

