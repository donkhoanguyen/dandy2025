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

# Quest generation agents
from quests.agents.relationship_analyst import RelationshipAnalyst
from quests.agents.quest_generator import QuestGenerator
from quests.agents.message_coach import MessageCoach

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
    
    Flow:
    1. RelationshipAnalyst: Find quest candidates and compute relationship metrics
    2. QuestGenerator: Rank candidates and select top N quests
    3. MessageCoach: Generate personalized quest titles, explanations, and messages
    """
    try:
        print(f"\n{'='*80}")
        print(f"🎯 [API] Generating quests for user: {user_id}")
        print(f"📅 [API] Horizon: {horizon_days} days, Limit: {limit}")
        print(f"{'='*80}\n")
        
        # Step 1: Find quest candidates
        print("🔍 [API] Step 1: Finding quest candidates...")
        analyst = RelationshipAnalyst()
        analysis_result = analyst.process(user_id, horizon_days)
        candidates = analysis_result.get('quest_candidates', [])
        print(f"✅ [API] Found {len(candidates)} candidates")
        
        if not candidates:
            print("⚠️  [API] No quest candidates found")
            return {
        "user_id": user_id,
                "generated_at": datetime.now().isoformat(),
        "horizon_days": horizon_days,
                "quests": []
            }
        
        # Step 2: Rank and select top quests
        print(f"\n📊 [API] Step 2: Ranking and selecting top {limit} quests...")
        generator = QuestGenerator()
        ranked_quests = generator.process(candidates, limit)
        print(f"✅ [API] Selected {len(ranked_quests)} quests")
        
        if not ranked_quests:
            print("⚠️  [API] No quests after ranking")
            return {
                "user_id": user_id,
                "generated_at": datetime.now().isoformat(),
                "horizon_days": horizon_days,
                "quests": []
            }
        
        # Step 3: Generate personalized messages for each quest
        print(f"\n💬 [API] Step 3: Generating personalized messages...")
        message_coach = MessageCoach(user_id=user_id)
        final_quests = []
        
        for i, quest in enumerate(ranked_quests, 1):
            print(f"   [{i}/{len(ranked_quests)}] Generating message for {quest.get('name', 'Unknown')}...")
            try:
                complete_quest = message_coach.process(quest, user_id)
                final_quests.append(complete_quest)
            except Exception as e:
                print(f"   ⚠️  Error generating message for {quest.get('name')}: {e}")
                # Include quest without message if generation fails
                final_quests.append({
                    **quest,
                    "quest_title": f"Reach out to {quest.get('name', 'them')}",
                    "quest_explanation": quest.get('reason', 'Time to reconnect'),
                    "suggested_message": f"Hey {quest.get('name', 'there')}! How have you been?"
                })
        
        print(f"✅ [API] Generated {len(final_quests)} complete quests")
        
        # Format response
        formatted_quests = []
        for quest in final_quests:
            formatted_quest = {
                "quest_id": f"quest-{quest.get('person_id', 'unknown')}-{datetime.now().timestamp()}",
                "quest_type": quest.get('quest_type', 'GENERIC_SOCIAL_PING'),
                "priority": quest.get('priority', 0.0),
                "quest_title": quest.get('quest_title', ''),
                "quest_explanation": quest.get('quest_explanation', ''),
                "suggested_message": quest.get('suggested_message', ''),
                "person": {
                    "name": quest.get('name', 'Unknown'),
                    "actor_id": quest.get('person_id', '')
                },
                "reason": quest.get('reason', ''),
                "metadata": {
                    "relationship_type": quest.get('relationship_type'),
                    "relationship_strength": quest.get('relationship_strength'),
                    "last_interaction_at": quest.get('last_interaction_at'),
                    "upcoming_events": quest.get('upcoming_events', []),
                    "open_tasks": quest.get('open_tasks', [])
                }
            }
            formatted_quests.append(formatted_quest)
        
        print(f"\n{'='*80}")
        print(f"✅ [API] Quest generation complete!")
        print(f"{'='*80}\n")
        
        return {
            "user_id": user_id,
            "generated_at": datetime.now().isoformat(),
            "horizon_days": horizon_days,
            "quests": formatted_quests
        }
        
    except Exception as e:
        print(f"\n❌ [API] Error generating quests: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={
                "error": str(e),
                "user_id": user_id,
                "generated_at": datetime.now().isoformat(),
                "quests": []
            }
        )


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
    
    Returns all people the user has relationships with, including:
    - person_id
    - name
    - last_interaction (most recent interaction timestamp)
    - relationship_strength (computed from interactions)
    - tags (labels and interests from Actor node)
    """
    try:
        print(f"\n{'='*80}")
        print(f"👥 [API] Fetching people for user: {user_id}")
        print(f"{'='*80}\n")
        
        from shared.kg_client import KGClient
        from quests.agents.relationship_analyst import RelationshipAnalyst
        
        kg_client = KGClient()
        analyst = RelationshipAnalyst()
        
        # Query to get all people with their relationship info and last interaction
        # First get all people with relationships
        query = """
        MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor {kind: "person"})
        WITH person, rel
        // Get the most recent interaction for each person
        OPTIONAL MATCH (user:Actor {actor_id: $user_id, kind: "user"})<-[:INVOLVES]-(i:Interaction)-[:INVOLVES]->(person)
        WHERE i.timestamp IS NOT NULL
        WITH person, rel, i
        ORDER BY person.actor_id, i.timestamp DESC
        WITH person, rel, head(collect(i)) AS last_interaction
        RETURN person.actor_id AS person_id,
               person.name AS name,
               COALESCE(rel.relationship_type, 'other') AS relationship_type,
               COALESCE(rel.strength, 0.0) AS relationship_strength_from_rel,
               last_interaction.timestamp AS last_interaction_timestamp,
               COALESCE(person.labels, []) AS labels,
               COALESCE(person.tags, []) AS tags
        ORDER BY person.name
        """
        
        results = kg_client.execute_query(query, {"user_id": user_id})
        
        people = []
        for record in results:
            person_id = record.get('person_id')
            if not person_id:
                continue
            
            # Compute fresh relationship strength using RelationshipAnalyst
            relationship_strength = analyst.compute_relationship_strength(user_id, person_id)
            
            # If no computed strength, fall back to relationship node strength
            if relationship_strength == 0.0:
                relationship_strength = record.get('relationship_strength_from_rel', 0.0)
            
            # Combine labels and tags for the tags array
            labels = record.get('labels', []) or []
            tags = record.get('tags', []) or []
            all_tags = list(set(labels + tags))  # Remove duplicates
            
            # Get last interaction timestamp
            last_interaction = record.get('last_interaction_timestamp')
            last_interaction_str = None
            if last_interaction:
                # Handle Neo4j datetime objects
                if hasattr(last_interaction, 'iso_format'):
                    last_interaction_str = last_interaction.iso_format()
                elif isinstance(last_interaction, str):
                    last_interaction_str = last_interaction
                elif hasattr(last_interaction, 'get'):
                    # Neo4j datetime dict structure
                    try:
                        year = last_interaction.get('year') or last_interaction.get('Year') or datetime.now().year
                        month = last_interaction.get('month') or last_interaction.get('Month') or 1
                        day = last_interaction.get('day') or last_interaction.get('Day') or 1
                        hour = last_interaction.get('hour') or last_interaction.get('Hour') or 0
                        minute = last_interaction.get('minute') or last_interaction.get('Minute') or 0
                        second = last_interaction.get('second') or last_interaction.get('Second') or 0
                        dt = datetime(year, month, day, hour, minute, second)
                        last_interaction_str = dt.isoformat()
                    except:
                        pass
            
            person_data = {
                "person_id": person_id,
                "name": record.get('name', 'Unknown'),
                "last_interaction": last_interaction_str,
                "relationship_strength": float(relationship_strength),
                "tags": all_tags
            }
            people.append(person_data)
        
        print(f"✅ [API] Found {len(people)} people")
        print(f"{'='*80}\n")
        
        return {"people": people}
        
    except Exception as e:
        print(f"❌ [API] Error fetching people: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "people": []}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

