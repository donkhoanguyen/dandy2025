"""
LLM Client: Abstracts OpenAI/Anthropic API calls
"""

import os
import json
import base64
from typing import Dict, Optional, Union
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class LLMClient:
    """LLM client for OpenAI/Anthropic API"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set")
        
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.vision_model = os.getenv("VISION_MODEL", "gpt-4o")
        self.client = OpenAI(api_key=self.api_key)
    
    def call(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Call LLM with prompt
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            
        Returns:
            LLM response text
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"LLM call failed: {str(e)}")
    
    def call_json(self, prompt: str, system_prompt: Optional[str] = None) -> Dict:
        """
        Call LLM and parse JSON response
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            
        Returns:
            Parsed JSON as dict
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.3
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}")
        except Exception as e:
            raise Exception(f"LLM JSON call failed: {str(e)}")
    
    def extract_from_image(self, image_bytes: bytes, prompt: Optional[str] = None) -> str:
        """
        Extract text and context from image using OpenAI Vision API
        
        Args:
            image_bytes: Image file bytes
            prompt: Optional prompt for what to extract (default: general description)
            
        Returns:
            Extracted text/description from image
        """
        if prompt is None:
            prompt = "Extract all text and describe the content of this image. Include any dates, names, events, or important information visible."
        
        # Encode image to base64
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        
        try:
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Vision API call failed: {str(e)}")
    
    def transcribe_audio(self, audio_bytes: bytes, filename: str = "audio.mp3") -> str:
        """
        Transcribe audio using OpenAI Whisper API
        
        Args:
            audio_bytes: Audio file bytes
            filename: Filename with extension (e.g., "audio.mp3", "audio.m4a", "audio.webm")
            
        Returns:
            Transcribed text string
        """
        try:
            print(f"\n🎤 [WHISPER] Starting transcription for {filename} ({len(audio_bytes)} bytes)")
            
            # Save audio bytes to a temporary file-like object
            import io
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = filename
            
            # Call Whisper API
            print(f"🎤 [WHISPER] Calling OpenAI Whisper API...")
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
            
            print(f"✅ [WHISPER] Transcription complete!")
            print(f"📝 [WHISPER] Transcribed text: {transcript}")
            print("-" * 80)
            
            return transcript
        except Exception as e:
            print(f"❌ [WHISPER] Transcription failed: {str(e)}")
            raise Exception(f"Whisper transcription failed: {str(e)}")
    
    def extract_entities_from_text(self, text: str, extraction_prompt: str) -> Dict:
        """
        Extract structured entities from text using LLM with JSON mode
        
        Args:
            text: Text to extract entities from
            extraction_prompt: System prompt describing what to extract
            
        Returns:
            Dict with extracted entities
        """
        print(f"\n🤖 [ENTITY EXTRACTION] Starting entity extraction from text...")
        print(f"📄 [ENTITY EXTRACTION] Input text: {text[:200]}{'...' if len(text) > 200 else ''}")
        print(f"🤖 [ENTITY EXTRACTION] Calling ChatGPT API for entity extraction...")
        
        user_prompt = f"Extract information from the following text:\n\n{text}"
        
        result = self.call_json(prompt=user_prompt, system_prompt=extraction_prompt)
        
        print(f"✅ [ENTITY EXTRACTION] Extraction complete!")
        print(f"👥 [ENTITY EXTRACTION] People found: {len(result.get('people', []))}")
        print(f"📅 [ENTITY EXTRACTION] Events found: {len(result.get('events', []))}")
        print(f"✅ [ENTITY EXTRACTION] Tasks found: {len(result.get('tasks', []))}")
        print(f"🎯 [ENTITY EXTRACTION] Interests found: {len(result.get('interests', []))}")
        
        if result.get('people'):
            print(f"   People: {[p.get('name', 'Unknown') for p in result.get('people', [])]}")
        if result.get('events'):
            print(f"   Events: {[e.get('title', 'Unknown') for e in result.get('events', [])]}")
        if result.get('tasks'):
            print(f"   Tasks: {[t.get('description', 'Unknown') for t in result.get('tasks', [])]}")
        
        print("-" * 80)
        
        return result

