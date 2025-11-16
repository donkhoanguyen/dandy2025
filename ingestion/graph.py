"""
LangGraph workflow for Ingestion Pipeline
Ingestion Agent → Memory Agent

NOTE: LangGraph removed - this file is kept for reference but not used.
Use agents directly instead (see main.py).
"""

from typing import TypedDict, Optional
from datetime import datetime
# from langgraph.graph import StateGraph, END  # LangGraph removed

from .agents.ingestion_agent import IngestionAgent
from .agents.memory_agent import MemoryAgent


class IngestionState(TypedDict):
    """State for ingestion workflow"""
    user_id: str
    raw_text: Optional[str]
    image_bytes: Optional[bytes]
    audio_bytes: Optional[bytes]
    audio_filename: Optional[str]  # e.g., "audio.mp3", "audio.m4a", "audio.webm"
    timestamp: datetime
    extracted_entities: Optional[dict]
    kg_update_summary: Optional[dict]
    error: Optional[str]


def ingestion_agent_node(state: IngestionState) -> IngestionState:
    """LangGraph node: Extract entities from text, image, or audio"""
    try:
        print(f"\n{'='*80}")
        print(f"🚀 [INGESTION GRAPH] Starting ingestion pipeline")
        print(f"👤 [INGESTION GRAPH] User ID: {state.get('user_id')}")
        print(f"📅 [INGESTION GRAPH] Timestamp: {state.get('timestamp')}")
        
        agent = IngestionAgent()
        
        # Priority: raw_text > audio > image
        text = state.get("raw_text")
        input_type = None
        
        # If no text, try transcribing audio
        if not text and state.get("audio_bytes"):
            input_type = "audio"
            audio_filename = state.get("audio_filename", "audio.mp3")
            print(f"🎙️ [INGESTION GRAPH] Processing audio input: {audio_filename}")
            text = agent.extract_text_from_audio(
                state["audio_bytes"],
                filename=audio_filename
            )
        
        # If still no text, try extracting from image
        elif not text and state.get("image_bytes"):
            input_type = "image"
            print(f"📸 [INGESTION GRAPH] Processing image input")
            text = agent.extract_text_from_image(state["image_bytes"])
        
        elif text:
            input_type = "text"
            print(f"📝 [INGESTION GRAPH] Processing text input")
        
        if not text:
            print(f"❌ [INGESTION GRAPH] No text, audio, or image provided")
            state["error"] = "No text, audio, or image provided"
            return state
        
        print(f"✅ [INGESTION GRAPH] Text extracted from {input_type}")
        
        # Extract entities from the text (whether from raw text, audio transcription, or image OCR)
        extracted = agent.process(text)
        state["extracted_entities"] = extracted
        
        print(f"✅ [INGESTION GRAPH] Ingestion pipeline complete!")
        print(f"{'='*80}\n")
        
        return state
        
    except Exception as e:
        print(f"❌ [INGESTION GRAPH] Error: {str(e)}")
        state["error"] = str(e)
        return state


def memory_agent_node(state: IngestionState) -> IngestionState:
    """LangGraph node: Store entities in Knowledge Graph"""
    try:
        agent = MemoryAgent()
        
        summary = agent.process(
            user_id=state["user_id"],
            extraction=state["extracted_entities"],
            raw_text=state.get("raw_text", ""),
            timestamp=state["timestamp"]
        )
        
        state["kg_update_summary"] = summary
        return state
        
    except Exception as e:
        state["error"] = str(e)
        return state


def create_ingestion_graph():
    """Create and compile the ingestion LangGraph workflow
    
    NOTE: This function is disabled - LangGraph removed.
    Use agents directly instead (see main.py).
    """
    raise NotImplementedError("LangGraph removed - use agents directly instead")
    # graph = StateGraph(IngestionState)
    # 
    # # Add nodes
    # graph.add_node("ingestion_agent", ingestion_agent_node)
    # graph.add_node("memory_agent", memory_agent_node)
    # 
    # # Define edges
    # graph.set_entry_point("ingestion_agent")
    # graph.add_edge("ingestion_agent", "memory_agent")
    # graph.add_edge("memory_agent", END)
    # 
    # return graph.compile()

