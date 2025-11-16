"""
Ingestion Agent: Extracts entities from text using LLM
"""

from typing import Dict, Optional
from shared.llm_client import LLMClient
from shared.prompts import EXTRACTION_PROMPT


class IngestionAgent:
    """Extracts people, events, tasks, interests, and sentiment from text"""
    
    def __init__(self):
        self.llm_client = LLMClient()
    
    def process(self, text: str) -> Dict:
        """
        Extract entities from text using LLM
        
        Args:
            text: Raw text to extract from
            
        Returns:
            Dict with keys: people, events, interests, tasks, topics, sentiment
        """
        if not text or not text.strip():
            print(f"⚠️ [INGESTION AGENT] Empty text provided, returning empty entities")
            return {
                "people": [],
                "events": [],
                "interests": [],
                "topics": [],
                "tasks": [],
                "sentiment": {"overall": 0.0}
            }
        
        try:
            print(f"\n🔍 [INGESTION AGENT] Processing text for entity extraction...")
            print(f"📝 [INGESTION AGENT] Text length: {len(text)} characters")
            
            extracted = self.llm_client.extract_entities_from_text(
                text=text,
                extraction_prompt=EXTRACTION_PROMPT
            )
            
            # Ensure all required keys exist with defaults
            result = {
                "people": extracted.get("people", []),
                "events": extracted.get("events", []),
                "interests": extracted.get("interests", []),
                "topics": extracted.get("topics", []),
                "tasks": extracted.get("tasks", []),
                "sentiment": extracted.get("sentiment", {"overall": 0.0})
            }
            
            print(f"✅ [INGESTION AGENT] Entity extraction complete!")
            print(f"📊 [INGESTION AGENT] Summary: {len(result['people'])} people, {len(result['events'])} events, {len(result['tasks'])} tasks")
            
            return result
        except Exception as e:
            print(f"❌ [INGESTION AGENT] Entity extraction failed: {str(e)}")
            # Return empty structure on error
            return {
                "people": [],
                "events": [],
                "interests": [],
                "topics": [],
                "tasks": [],
                "sentiment": {"overall": 0.0},
                "error": str(e)
            }
    
    def extract_text_from_image(self, image_bytes: bytes) -> str:
        """
        Extract text and context from image using OpenAI Vision API
        
        Args:
            image_bytes: Image file bytes
            
        Returns:
            Extracted text/description string
        """
        try:
            # Use Vision API to extract text and describe image content
            extracted_text = self.llm_client.extract_from_image(
                image_bytes=image_bytes,
                prompt="Extract all visible text from this image. Also describe any important information like dates, names, events, or notifications. Be thorough and include all details."
            )
            return extracted_text
        except Exception as e:
            raise Exception(f"Failed to extract text from image: {str(e)}")
    
    def extract_text_from_audio(self, audio_bytes: bytes, filename: str = "audio.mp3") -> str:
        """
        Transcribe audio to text using OpenAI Whisper API
        
        Args:
            audio_bytes: Audio file bytes
            filename: Filename with extension (e.g., "audio.mp3", "audio.m4a", "audio.webm")
            
        Returns:
            Transcribed text string
        """
        try:
            print(f"\n🎙️ [INGESTION AGENT] Extracting text from audio file: {filename}")
            
            # Use Whisper API to transcribe audio
            transcribed_text = self.llm_client.transcribe_audio(
                audio_bytes=audio_bytes,
                filename=filename
            )
            
            print(f"✅ [INGESTION AGENT] Audio transcription received: {len(transcribed_text)} characters")
            
            return transcribed_text
        except Exception as e:
            print(f"❌ [INGESTION AGENT] Audio transcription failed: {str(e)}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")

