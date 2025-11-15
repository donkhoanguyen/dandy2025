"""
LangGraph workflow for Ingestion Pipeline
Ingestion Agent → Memory Agent
"""

from typing import TypedDict, Optional
from datetime import datetime
from langgraph.graph import StateGraph, END

from .agents.ingestion_agent import IngestionAgent
from .agents.memory_agent import MemoryAgent


class IngestionState(TypedDict):
    """State for ingestion workflow"""
    user_id: str
    raw_text: Optional[str]
    image_bytes: Optional[bytes]
    timestamp: datetime
    extracted_entities: Optional[dict]
    kg_update_summary: Optional[dict]
    error: Optional[str]


def ingestion_agent_node(state: IngestionState) -> IngestionState:
    """LangGraph node: Extract entities from text"""
    try:
        agent = IngestionAgent()
        
        # Handle OCR if image provided
        text = state.get("raw_text")
        if not text and state.get("image_bytes"):
            text = agent.extract_text_from_image(state["image_bytes"])
        
        if not text:
            state["error"] = "No text or image provided"
            return state
        
        # Extract entities
        extracted = agent.process(text)
        state["extracted_entities"] = extracted
        return state
        
    except Exception as e:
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
    """Create and compile the ingestion LangGraph workflow"""
    graph = StateGraph(IngestionState)
    
    # Add nodes
    graph.add_node("ingestion_agent", ingestion_agent_node)
    graph.add_node("memory_agent", memory_agent_node)
    
    # Define edges
    graph.set_entry_point("ingestion_agent")
    graph.add_edge("ingestion_agent", "memory_agent")
    graph.add_edge("memory_agent", END)
    
    return graph.compile()

