# 03a. LangGraph Architecture

**Previous:** [Agent Architecture](03-agent-architecture.md) | **Next:** [Ontology](04-ontology.md)

---

## LangGraph Overview

This system uses **LangGraph** to orchestrate the agent pipeline. LangGraph provides:
- State management across agents
- Conditional routing between agents
- Error handling and retries
- Visualization of agent workflows

---

## LangGraph State Schema

The shared state between agents:

```python
from typing import TypedDict, List, Optional
from datetime import datetime

class AgentState(TypedDict):
    """Shared state across all agents in the LangGraph workflow"""
    # Input
    user_id: str
    raw_text: Optional[str]
    image_bytes: Optional[bytes]
    timestamp: datetime
    
    # Ingestion Agent output
    extracted_entities: Optional[dict]  # From Ingestion Agent
    
    # Memory Agent output
    kg_update_summary: Optional[dict]  # What was added to Neo4j
    
    # Relationship Analyst output
    relationship_metrics: Optional[dict]
    quest_candidates: Optional[List[dict]]
    
    # Quest Generator output
    ranked_quests: Optional[List[dict]]
    
    # Message Coach output
    final_quests: Optional[List[dict]]  # Complete quests with messages
    
    # Error handling
    error: Optional[str]
    current_agent: Optional[str]
```

---

## LangGraph Workflows

### Workflow 1: Ingestion Pipeline

```python
from langgraph.graph import StateGraph, END

# Create graph
ingestion_graph = StateGraph(AgentState)

# Add nodes (agents)
ingestion_graph.add_node("ingestion_agent", ingestion_agent_node)
ingestion_graph.add_node("memory_agent", memory_agent_node)

# Define edges
ingestion_graph.set_entry_point("ingestion_agent")
ingestion_graph.add_edge("ingestion_agent", "memory_agent")
ingestion_graph.add_edge("memory_agent", END)

# Compile
ingestion_app = ingestion_graph.compile()
```

**Flow:**
```
START → ingestion_agent → memory_agent → END
```

### Workflow 2: Quest Generation Pipeline

```python
quest_graph = StateGraph(AgentState)

# Add nodes
quest_graph.add_node("relationship_analyst", relationship_analyst_node)
quest_graph.add_node("quest_generator", quest_generator_node)
quest_graph.add_node("message_coach", message_coach_node)

# Define edges with conditional routing
quest_graph.set_entry_point("relationship_analyst")
quest_graph.add_edge("relationship_analyst", "quest_generator")
quest_graph.add_edge("quest_generator", "message_coach")
quest_graph.add_edge("message_coach", END)

quest_app = quest_graph.compile()
```

**Flow:**
```
START → relationship_analyst → quest_generator → message_coach → END
```

---

## Agent Node Implementation Pattern

Each agent is implemented as a LangGraph node function:

```python
from langgraph.graph import StateGraph

def ingestion_agent_node(state: AgentState) -> AgentState:
    """LangGraph node for Ingestion Agent"""
    try:
        # Get input from state
        raw_text = state.get("raw_text")
        if not raw_text:
            # Handle OCR if image_bytes present
            if state.get("image_bytes"):
                raw_text = extract_text_from_image(state["image_bytes"])
        
        # Call Ingestion Agent
        from agents.ingestion_agent import IngestionAgent
        agent = IngestionAgent()
        extracted = agent.process(raw_text)
        
        # Update state
        state["extracted_entities"] = extracted
        state["current_agent"] = "ingestion_agent"
        return state
        
    except Exception as e:
        state["error"] = str(e)
        state["current_agent"] = "ingestion_agent"
        return state

def memory_agent_node(state: AgentState) -> AgentState:
    """LangGraph node for Memory Agent"""
    try:
        extracted = state.get("extracted_entities")
        user_id = state["user_id"]
        timestamp = state["timestamp"]
        
        # Call Memory Agent
        from agents.memory_agent import MemoryAgent
        agent = MemoryAgent()
        summary = agent.process(user_id, extracted, timestamp)
        
        # Update state
        state["kg_update_summary"] = summary
        state["current_agent"] = "memory_agent"
        return state
        
    except Exception as e:
        state["error"] = str(e)
        state["current_agent"] = "memory_agent"
        return state
```

---

## Conditional Routing (Advanced)

For more complex flows, use conditional edges:

```python
def should_continue_quest_generation(state: AgentState) -> str:
    """Conditional routing based on quest candidates"""
    candidates = state.get("quest_candidates", [])
    if len(candidates) == 0:
        return "end"  # No candidates, skip quest generation
    return "continue"

quest_graph.add_conditional_edges(
    "relationship_analyst",
    should_continue_quest_generation,
    {
        "continue": "quest_generator",
        "end": END
    }
)
```

---

## Error Handling

LangGraph provides built-in error handling:

```python
from langgraph.checkpoint.memory import MemorySaver

# Add checkpointing for error recovery
memory = MemorySaver()
ingestion_app = ingestion_graph.compile(checkpointer=memory)

# Retry on error
config = {"configurable": {"thread_id": "1"}}
result = ingestion_app.invoke(initial_state, config)
```

---

## Integration with FastAPI

```python
from fastapi import FastAPI
from langgraph.graph import StateGraph

app = FastAPI()

# Initialize LangGraph apps
ingestion_app = create_ingestion_graph()
quest_app = create_quest_graph()

@app.post("/ingest/text")
async def ingest_text(request: IngestRequest):
    # Create initial state
    initial_state = {
        "user_id": request.user_id,
        "raw_text": request.text,
        "timestamp": request.timestamp,
        "image_bytes": None
    }
    
    # Run LangGraph workflow
    result = ingestion_app.invoke(initial_state)
    
    # Return summary
    return result["kg_update_summary"]

@app.get("/quests")
async def get_quests(user_id: str, horizon_days: int = 14):
    # Create initial state
    initial_state = {
        "user_id": user_id,
        "horizon_days": horizon_days
    }
    
    # Run LangGraph workflow
    result = quest_app.invoke(initial_state)
    
    # Return quests
    return {"quests": result["final_quests"]}
```

---

## Benefits of LangGraph

1. **State Management**: Automatic state passing between agents
2. **Visualization**: Can visualize workflows with `ingestion_app.get_graph().draw_mermaid()`
3. **Checkpointing**: Built-in state persistence and recovery
4. **Error Handling**: Structured error propagation
5. **Testing**: Easy to test individual nodes or full workflows
6. **Monitoring**: Built-in observability

---

## Implementation Structure

```
dandy2025/
├── ingestion/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── ingestion_agent.py      # Ingestion Agent class
│   │   └── memory_agent.py          # Memory Agent class
│   └── graph.py                     # LangGraph workflow for ingestion
│
├── quests/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── relationship_analyst.py  # Relationship Analyst Agent
│   │   ├── quest_generator.py       # Quest Generator Agent
│   │   └── message_coach.py         # Message Coach Agent
│   └── graph.py                     # LangGraph workflow for quests
│
├── shared/
│   ├── __init__.py
│   ├── db_client.py                 # SQL database client
│   ├── llm_client.py                # LLM client
│   └── prompts.py                   # All LLM prompts
│
├── main.py                          # FastAPI app
├── requirements.txt
├── .env
└── docs/                            # Documentation
```

**Benefits:**
- Each workflow (ingestion/quests) is self-contained
- Shared utilities in one place
- Easy to test: `python -m ingestion.graph` or `python -m quests.graph`
- Clear imports: `from ingestion.agents import IngestionAgent`

---

**Next:** [Ontology](04-ontology.md) → [Data Model](05-data-model.md)

