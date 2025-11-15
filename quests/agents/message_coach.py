"""
Message Coach Agent: Generates quest titles, explanations, and suggested messages
"""

from typing import Dict
from shared.llm_client import LLMClient
from shared.prompts import MESSAGE_COACH_PROMPT


class MessageCoach:
    """Generates quest content and suggested messages"""
    
    def __init__(self):
        self.llm_client = LLMClient()
    
    def process(self, quest_candidate: Dict) -> Dict:
        """
        Generate quest title, explanation, and suggested message
        
        Args:
            quest_candidate: Quest candidate with person context
            
        Returns:
            Complete quest object with title, explanation, and message
        """
        # TODO: Implement LLM message generation
        # For now, return stub data
        return {
            "quest_title": "",
            "quest_explanation": "",
            "suggested_message": ""
        }

