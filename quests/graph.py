"""
LangGraph workflow for Quest Generation Pipeline
Relationship Analyst → Quest Generator → Message Coach

NOTE: LangGraph removed - this file is kept for reference but not used.
Use agents directly instead.
"""

from typing import TypedDict, List, Optional
# from langgraph.graph import StateGraph, END  # LangGraph removed

from .agents.relationship_analyst import RelationshipAnalyst
from .agents.quest_generator import QuestGenerator
from .agents.message_coach import MessageCoach


class QuestState(TypedDict):
    """State for quest generation workflow"""
    user_id: str
    horizon_days: int
    limit: int
    relationship_metrics: Optional[dict]
    quest_candidates: Optional[List[dict]]
    ranked_quests: Optional[List[dict]]
    final_quests: Optional[List[dict]]
    error: Optional[str]


def relationship_analyst_node(state: QuestState) -> QuestState:
    """LangGraph node: Analyze relationships and find candidates"""
    try:
        agent = RelationshipAnalyst()
        
        result = agent.process(
            user_id=state["user_id"],
            horizon_days=state.get("horizon_days", 14)
        )
        
        state["relationship_metrics"] = result["relationship_metrics"]
        state["quest_candidates"] = result["quest_candidates"]
        return state
        
    except Exception as e:
        state["error"] = str(e)
        return state


def quest_generator_node(state: QuestState) -> QuestState:
    """LangGraph node: Rank and select top quests"""
    try:
        agent = QuestGenerator()
        
        ranked = agent.process(
            candidates=state.get("quest_candidates", []),
            limit=state.get("limit", 7)
        )
        
        state["ranked_quests"] = ranked
        return state
        
    except Exception as e:
        state["error"] = str(e)
        return state


def message_coach_node(state: QuestState) -> QuestState:
    """LangGraph node: Generate quest content and messages"""
    try:
        agent = MessageCoach()
        
        final_quests = []
        for quest in state.get("ranked_quests", []):
            complete_quest = agent.process(quest)
            complete_quest.update(quest)  # Merge metadata
            final_quests.append(complete_quest)
        
        state["final_quests"] = final_quests
        return state
        
    except Exception as e:
        state["error"] = str(e)
        return state


def create_quest_graph():
    """Create and compile the quest generation LangGraph workflow
    
    NOTE: This function is disabled - LangGraph removed.
    Use agents directly instead.
    """
    raise NotImplementedError("LangGraph removed - use agents directly instead")
    # graph = StateGraph(QuestState)
    # 
    # # Add nodes
    # graph.add_node("relationship_analyst", relationship_analyst_node)
    # graph.add_node("quest_generator", quest_generator_node)
    # graph.add_node("message_coach", message_coach_node)
    # 
    # # Define edges
    # graph.set_entry_point("relationship_analyst")
    # graph.add_edge("relationship_analyst", "quest_generator")
    # graph.add_edge("quest_generator", "message_coach")
    # graph.add_edge("message_coach", END)
    # 
    # return graph.compile()

