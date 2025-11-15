"""
FastAPI application for Relationship Quest Agent
Locket-style memory creation: quick capture of photos or text
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from ingestion import create_ingestion_graph
from quests import create_quest_graph

app = FastAPI(title="Relationship Quest Agent")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LangGraph workflows (lazy loading to handle import errors)
ingestion_app = None
quest_app = None

def get_ingestion_app():
    """Lazy load ingestion graph"""
    global ingestion_app
    if ingestion_app is None:
        try:
            ingestion_app = create_ingestion_graph()
        except Exception as e:
            print(f"Warning: Could not create ingestion graph: {e}")
            # Return a stub app that returns mock data
            ingestion_app = lambda state: {
                **state,
                "kg_update_summary": {
                    "people_created": 0,
                    "tasks_created": 0,
                    "events_created": 0,
                    "interests_created": 0
                }
            }
    return ingestion_app

def get_quest_app():
    """Lazy load quest graph"""
    global quest_app
    if quest_app is None:
        try:
            quest_app = create_quest_graph()
        except Exception as e:
            print(f"Warning: Could not create quest graph: {e}")
            # Return a stub app that returns mock data
            quest_app = lambda state: {
                **state,
                "final_quests": []
            }
    return quest_app


class MemoryTextRequest(BaseModel):
    """Request model for text-based memory creation"""
    user_id: str
    text: str
    timestamp: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "Relationship Quest Agent API - Locket-style Memory Creation"}


@app.post("/memories")
async def create_memory(
    user_id: str = Form(...),
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Locket-style memory creation: Create a memory from either a photo or text.
    
    - Send a photo: Upload image file
    - Send text: Provide text in form data
    - Exactly one of (image, text) must be provided
    
    This creates a memory that gets processed to extract relationships,
    events, tasks, and other entities.
    """
    # Validate that exactly one input is provided
    if not image and not text:
        raise HTTPException(
            status_code=400,
            detail="Either 'image' or 'text' must be provided"
        )
    
    if image and text:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'image' OR 'text', not both"
        )
    
    # Prepare state
    image_bytes = None
    raw_text = text
    
    if image:
        image_bytes = await image.read()
        raw_text = None
    
    # Create initial state for ingestion pipeline
    initial_state = {
        "user_id": user_id,
        "raw_text": raw_text,
        "image_bytes": image_bytes,
        "timestamp": datetime.now(),
        "extracted_entities": None,
        "kg_update_summary": None,
        "error": None
    }
    
    # Run LangGraph ingestion workflow
    app_instance = get_ingestion_app()
    if hasattr(app_instance, 'invoke'):
        result = app_instance.invoke(initial_state)
    else:
        # Stub function
        result = app_instance(initial_state)
    
    if result.get("error"):
        return JSONResponse(
            status_code=500,
            content={"error": result["error"]}
        )
    
    # Return memory creation result
    summary = result.get("kg_update_summary", {})
    return {
        "memory_id": f"memory-{datetime.now().timestamp()}",
        "created_at": datetime.now().isoformat(),
        "type": "photo" if image else "text",
        "status": "created",
        **summary
    }


# Keep legacy endpoints for backward compatibility
@app.post("/ingest/text")
async def ingest_text(
    user_id: str,
    text: str,
    timestamp: Optional[str] = None,
    source: str = "note"
):
    """
    Legacy endpoint: Ingest text content and extract entities
    (Use /memories instead for Locket-style memory creation)
    """
    initial_state = {
        "user_id": user_id,
        "raw_text": text,
        "image_bytes": None,
        "timestamp": datetime.fromisoformat(timestamp) if timestamp else datetime.now(),
        "extracted_entities": None,
        "kg_update_summary": None,
        "error": None
    }
    
    app_instance = get_ingestion_app()
    if hasattr(app_instance, 'invoke'):
        result = app_instance.invoke(initial_state)
    else:
        # Stub function
        result = app_instance(initial_state)
    
    if result.get("error"):
        return JSONResponse(
            status_code=500,
            content={"error": result["error"]}
        )
    
    return result.get("kg_update_summary", {})


@app.post("/ingest/image")
async def ingest_image(
    user_id: str = Form(...),
    image: UploadFile = File(...)
):
    """
    Legacy endpoint: Ingest image (screenshot) via OCR
    (Use /memories instead for Locket-style memory creation)
    """
    image_bytes = await image.read()
    
    initial_state = {
        "user_id": user_id,
        "raw_text": None,
        "image_bytes": image_bytes,
        "timestamp": datetime.now(),
        "extracted_entities": None,
        "kg_update_summary": None,
        "error": None
    }
    
    app_instance = get_ingestion_app()
    if hasattr(app_instance, 'invoke'):
        result = app_instance.invoke(initial_state)
    else:
        # Stub function
        result = app_instance(initial_state)
    
    if result.get("error"):
        return JSONResponse(
            status_code=500,
            content={"error": result["error"]}
        )
    
    return {
        "status": "ok",
        "extracted_text_preview": result.get("raw_text", "")[:100],
        **result.get("kg_update_summary", {})
    }


@app.get("/quests")
async def get_quests(
    user_id: str,
    horizon_days: int = 14,
    limit: int = 7
):
    """
    Generate quests for the next horizon_days
    """
    initial_state = {
        "user_id": user_id,
        "horizon_days": horizon_days,
        "limit": limit,
        "relationship_metrics": None,
        "quest_candidates": None,
        "ranked_quests": None,
        "final_quests": None,
        "error": None
    }
    
    app_instance = get_quest_app()
    if hasattr(app_instance, 'invoke'):
        result = app_instance.invoke(initial_state)
    else:
        # Stub function
        result = app_instance(initial_state)
    
    if result.get("error"):
        return JSONResponse(
            status_code=500,
            content={"error": result["error"]}
        )
    
    return {
        "user_id": user_id,
        "generated_at": datetime.now().isoformat(),
        "quests": result.get("final_quests", [])
    }


@app.get("/people")
async def get_people(user_id: str):
    """
    List people and basic stats
    """
    # TODO: Query Neo4j directly
    return {"people": []}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

