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

# Direct agent imports - no LangGraph
from ingestion.agents.ingestion_agent import IngestionAgent
from ingestion.agents.memory_agent import MemoryAgent
from ingestion.form_generator import generate_form_data, form_data_to_entities

app = FastAPI(title="Relationship Quest Agent")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MemoryTextRequest(BaseModel):
    """Request model for text-based memory creation"""
    user_id: str
    text: str
    timestamp: Optional[str] = None


class ConfirmMemoryRequest(BaseModel):
    """Request model for confirming reviewed memory"""
    user_id: str
    memory_id: str
    raw_text: str
    form_data: dict


@app.get("/")
async def root():
    return {"message": "Relationship Quest Agent API - Locket-style Memory Creation"}


@app.post("/memories")
async def create_memory(
    user_id: str = Form(...),
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None)
):
    """
    Locket-style memory creation: Create a memory from photo, text, or voice.
    
    - Send a photo: Upload image file
    - Send text: Provide text in form data
    - Send voice: Upload audio file (mp3, m4a, webm, etc.)
    - Exactly one of (image, text, audio) must be provided
    
    This creates a memory that gets processed to extract relationships,
    events, tasks, and other entities.
    """
    # Count how many inputs are provided
    input_count = sum([bool(text), bool(image), bool(audio)])
    
    if input_count == 0:
        raise HTTPException(
            status_code=400,
            detail="Either 'image', 'text', or 'audio' must be provided"
        )
    
    if input_count > 1:
        raise HTTPException(
            status_code=400,
            detail="Provide exactly one of: 'image', 'text', or 'audio'"
        )
    
    # Prepare state
    image_bytes = None
    audio_bytes = None
    audio_filename = None
    raw_text = text
    
    if image:
        image_bytes = await image.read()
        raw_text = None
        print(f"\n📸 [API] Received image upload: {image.filename} ({len(image_bytes)} bytes)")
    elif audio:
        audio_bytes = await audio.read()
        audio_filename = audio.filename or "audio.mp3"
        raw_text = None
        print(f"\n🎙️ [API] Received audio upload: {audio_filename} ({len(audio_bytes)} bytes)")
    elif text:
        print(f"\n📝 [API] Received text input: {len(text)} characters")
    
    # Process directly with agents (no LangGraph)
    print(f"\n{'='*80}")
    print(f"🚀 [API] Starting ingestion pipeline")
    print(f"👤 [API] User ID: {user_id}")
    print(f"📅 [API] Timestamp: {datetime.now()}")
    
    try:
        # Step 1: Extract text from input (audio, image, or use raw text)
        ingestion_agent = IngestionAgent()
        text = raw_text
        
        if audio_bytes:
            print(f"🎙️ [API] Transcribing audio...")
            text = ingestion_agent.extract_text_from_audio(audio_bytes, audio_filename)
        elif image_bytes:
            print(f"📸 [API] Extracting text from image...")
            text = ingestion_agent.extract_text_from_image(image_bytes)
        
        if not text:
            raise HTTPException(status_code=400, detail="No text could be extracted from input")
        
        print(f"✅ [API] Text extracted: {len(text)} characters")
        
        # Step 2: Extract entities from text
        print(f"🤖 [API] Extracting entities...")
        extracted_entities = ingestion_agent.process(text)
        
        # Step 3: Generate form data for frontend review/editing
        print(f"📋 [API] Generating form structure...")
        form_data = generate_form_data(extracted_entities)
        print(f"✅ [API] Generated form with {len(form_data['fields'])} fields")
        
        # Generate memory ID
        memory_id = f"memory-{datetime.now().timestamp()}"
        
        # Determine memory type
        if image:
            memory_type = "photo"
        elif audio:
            memory_type = "voice"
        else:
            memory_type = "text"
        
        print(f"✅ [API] Extraction complete! Form ready for review.")
        print(f"{'='*80}\n")
        
        # Return form_data for frontend review (DO NOT store in KG yet)
        return {
            "memory_id": memory_id,
            "created_at": datetime.now().isoformat(),
            "type": memory_type,
            "status": "pending_review",
            "form_data": form_data,
            "raw_text": text  # Include raw text for confirmation step
        }
        
    except Exception as e:
        print(f"❌ [API] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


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
    # Process directly with agents (no LangGraph)
    try:
        ingestion_agent = IngestionAgent()
        
        if not text:
            raise HTTPException(status_code=400, detail="No text provided")
        
        # Extract entities
        extracted_entities = ingestion_agent.process(text)
        
        # Store in knowledge graph
        memory_agent = MemoryAgent()
        summary = memory_agent.process(
            user_id=user_id,
            extraction=extracted_entities,
            raw_text=text,
            timestamp=datetime.fromisoformat(timestamp) if timestamp else datetime.now()
        )
        
        return summary
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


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
    
    # Process directly with agents (no LangGraph)
    try:
        ingestion_agent = IngestionAgent()
        
        # Extract text from image
        extracted_text = ingestion_agent.extract_text_from_image(image_bytes)
        
        # Extract entities
        extracted_entities = ingestion_agent.process(extracted_text)
        
        # Store in knowledge graph
        memory_agent = MemoryAgent()
        summary = memory_agent.process(
            user_id=user_id,
            extraction=extracted_entities,
            raw_text=extracted_text,
            timestamp=datetime.now()
        )
        
        return {
            "status": "ok",
            "extracted_text_preview": extracted_text[:100],
            **summary
        }
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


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
    
    # TODO: Implement quest generation without LangGraph
    # For now, return empty quests
    return {
        "user_id": user_id,
        "generated_at": datetime.now().isoformat(),
        "quests": []
    }


@app.post("/memories/confirm")
async def confirm_memory(request: ConfirmMemoryRequest):
    """
    Confirm and store a reviewed memory in the knowledge graph.
    
    This endpoint accepts reviewed form_data from the frontend after user
    has reviewed and edited the extracted entities, then stores them in Neo4j.
    """
    print(f"\n{'='*80}")
    print(f"✅ [API] Confirming memory: {request.memory_id}")
    print(f"👤 [API] User ID: {request.user_id}")
    print(f"📅 [API] Timestamp: {datetime.now()}")
    
    try:
        # Convert reviewed form_data back to entities
        print(f"🔄 [API] Converting reviewed form_data to entities...")
        reviewed_entities = form_data_to_entities(request.form_data)
        
        # Count entities
        people_count = len(reviewed_entities.get("people", []))
        events_count = len(reviewed_entities.get("events", []))
        tasks_count = len(reviewed_entities.get("tasks", []))
        print(f"📊 [API] Reviewed entities: {people_count} people, {events_count} events, {tasks_count} tasks")
        
        # Store in knowledge graph
        print(f"💾 [API] Storing in knowledge graph...")
        memory_agent = MemoryAgent()
        summary = memory_agent.process(
            user_id=request.user_id,
            extraction=reviewed_entities,
            raw_text=request.raw_text,
            timestamp=datetime.now()
        )
        
        print(f"✅ [API] Memory confirmed and stored!")
        print(f"{'='*80}\n")
        
        return {
            "memory_id": request.memory_id,
            "status": "confirmed",
            "confirmed_at": datetime.now().isoformat(),
            **summary
        }
        
    except Exception as e:
        print(f"❌ [API] Error confirming memory: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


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

