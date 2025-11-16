"""
Test script for MemoryAgent end-to-end flow
Tests: extraction → MemoryAgent.process() → Neo4j storage
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingestion.agents.memory_agent import MemoryAgent
from ingestion.agents.ingestion_agent import IngestionAgent


def test_with_sample_extraction():
    """Test with a manually crafted extraction (simulating LLM output)"""
    print("="*80)
    print("🧪 Test 1: Manual Extraction → MemoryAgent → Neo4j")
    print("="*80)
    
    user_id = "test-user-123"
    raw_text = "Had lunch with Alice yesterday. She mentioned she's moving to NYC next month and working on an AI startup. We discussed her birthday party on March 15th. I should follow up with her about the startup."
    timestamp = datetime.now()
    
    # Simulate extraction result (what LLM would return)
    extraction = {
        "actors": [
            {
                "name": "Alice",
                "kind": "person",
                "domains": ["personal", "professional"],
                "labels": ["friend", "founder"],
                "primary_email": "alice@example.com",
                "location_hint": "NYC"
            }
        ],
        "relationships": [
            {
                "person_name": "Alice",
                "kind": "friend",
                "domains": ["personal", "professional"],
                "strength_hint": "close",
                "last_interaction_time_hint": "yesterday",
                "ideal_cadence_days_hint": 30
            }
        ],
        "interactions": [
            {
                "participant_names": ["test-user-123", "Alice"],
                "channel": "in_person",
                "time_range_hint": "yesterday",
                "summary": "Had lunch, discussed AI startup and upcoming move to NYC",
                "sentiment": 0.7,
                "depth": "deep"
            }
        ],
        "memories": [
            {
                "kind": "profile_fact",
                "about_actor_names": ["Alice"],
                "content": "Alice is moving to NYC next month",
                "time_hint": "next month",
                "salience_hint": "high"
            },
            {
                "kind": "profile_fact",
                "about_actor_names": ["Alice"],
                "content": "Alice is working on an AI startup",
                "salience_hint": "high"
            }
        ],
        "events": [
            {
                "title": "Alice's Birthday Party",
                "type": "social",
                "date_hint": "2024-03-15",
                "location": "NYC"
            }
        ],
        "tasks": [
            {
                "description": "Follow up with Alice about her startup",
                "due_date_hint": "2024-02-01",
                "person_name": "Alice"
            }
        ],
        "topics": [
            {"label": "AI startups"},
            {"label": "moving to NYC"}
        ],
        "interests": [
            {"label": "AI"},
            {"label": "entrepreneurship"}
        ],
        # Backwards-compatible format
        "people": [
            {
                "name": "Alice",
                "email": "alice@example.com",
                "role_hint": "friend",
                "interaction_direction": "mixed",
                "last_interaction_time_hint": "yesterday"
            }
        ],
        "sentiment": {
            "overall": 0.7
        }
    }
    
    print(f"\n📝 Raw text: {raw_text[:100]}...")
    print(f"👤 User ID: {user_id}")
    print(f"📅 Timestamp: {timestamp}")
    
    # Process with MemoryAgent
    memory_agent = MemoryAgent()
    print("\n💾 Processing with MemoryAgent...")
    summary = memory_agent.process(user_id, extraction, raw_text, timestamp)
    
    print("\n✅ Summary:")
    for key, value in summary.items():
        print(f"   - {key}: {value}")
    
    # Verify in Neo4j
    print("\n🔍 Verifying in Neo4j...")
    verify_storage(user_id, extraction)
    
    return summary


def test_with_real_ingestion():
    """Test with actual IngestionAgent extraction"""
    print("\n" + "="*80)
    print("🧪 Test 2: Real IngestionAgent → MemoryAgent → Neo4j")
    print("="*80)
    
    user_id = "test-user-123"
    raw_text = "Had lunch with Bob today. He's starting a new job at Google next week. We talked about machine learning and he mentioned his birthday is coming up on February 20th."
    timestamp = datetime.now()
    
    print(f"\n📝 Raw text: {raw_text}")
    print(f"👤 User ID: {user_id}")
    
    # Use real IngestionAgent
    ingestion_agent = IngestionAgent()
    print("\n🤖 Extracting entities with IngestionAgent...")
    extraction = ingestion_agent.process(raw_text)
    
    print(f"✅ Extracted: {len(extraction.get('people', []))} people, {len(extraction.get('events', []))} events, {len(extraction.get('tasks', []))} tasks")
    
    # Process with MemoryAgent
    memory_agent = MemoryAgent()
    print("\n💾 Processing with MemoryAgent...")
    summary = memory_agent.process(user_id, extraction, raw_text, timestamp)
    
    print("\n✅ Summary:")
    for key, value in summary.items():
        print(f"   - {key}: {value}")
    
    # Verify in Neo4j
    print("\n🔍 Verifying in Neo4j...")
    verify_storage(user_id, extraction)
    
    return summary


def verify_storage(user_id: str, extraction: Dict):
    """Verify data was stored correctly in Neo4j"""
    from shared.kg_client import KGClient
    
    kg = KGClient()
    
    # Check actors
    query = """
    MATCH (a:Actor)
    WHERE a.actor_id = $user_id OR a.kind = "person"
    RETURN a.actor_id, a.kind, a.name
    ORDER BY a.kind, a.name
    LIMIT 10
    """
    actors = kg.execute_query(query, {"user_id": user_id})
    print(f"\n   👥 Actors found: {len(actors)}")
    for actor in actors[:5]:
        print(f"      - {actor['a.kind']}: {actor['a.name']}")
    
    # Check relationships
    query = """
    MATCH (u:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(r:Relationship)-[:WITH]->(p:Actor)
    RETURN p.name, r.relationship_type, r.strength
    LIMIT 5
    """
    relationships = kg.execute_query(query, {"user_id": user_id})
    print(f"\n   🤝 Relationships found: {len(relationships)}")
    for rel in relationships:
        print(f"      - {rel['p.name']}: {rel.get('r.relationship_type', 'N/A')} (strength: {rel.get('r.strength', 'N/A')})")
    
    # Check interactions
    query = """
    MATCH (i:Interaction)-[:INVOLVES]->(a:Actor {actor_id: $user_id})
    WITH i, count(a) as participant_count
    RETURN i.interaction_id, i.channel, i.sentiment, participant_count, i.timestamp
    ORDER BY i.timestamp DESC
    LIMIT 3
    """
    interactions = kg.execute_query(query, {"user_id": user_id})
    print(f"\n   💬 Interactions found: {len(interactions)}")
    for inter in interactions:
        print(f"      - Channel: {inter.get('i.channel', 'N/A')}, Sentiment: {inter.get('i.sentiment', 'N/A')}, Participants: {inter.get('participant_count', 0)}")
    
    # Check memories
    query = """
    MATCH (m:Memory)-[:ABOUT_ACTOR]->(a:Actor)
    RETURN m.kind, m.content, a.name
    ORDER BY m.created_at DESC
    LIMIT 5
    """
    memories = kg.execute_query(query)
    print(f"\n   🧠 Memories found: {len(memories)}")
    for mem in memories[:3]:
        content = mem.get('m.content', '')[:50]
        print(f"      - {mem.get('m.kind', 'N/A')}: {content}... (about {mem.get('a.name', 'N/A')})")
    
    # Check events
    query = """
    MATCH (e:Event)
    RETURN e.title, e.type, e.date
    ORDER BY e.date DESC
    LIMIT 5
    """
    events = kg.execute_query(query)
    print(f"\n   📅 Events found: {len(events)}")
    for event in events:
        print(f"      - {event.get('e.title', 'N/A')} ({event.get('e.type', 'N/A')})")
    
    # Check tasks
    query = """
    MATCH (u:Actor {actor_id: $user_id, kind: "user"})-[:OWES_TASK]->(t:Task)
    RETURN t.description, t.status, t.due_date
    ORDER BY t.created_at DESC
    LIMIT 5
    """
    tasks = kg.execute_query(query, {"user_id": user_id})
    print(f"\n   ✅ Tasks found: {len(tasks)}")
    for task in tasks:
        desc = task.get('t.description', '')[:40]
        print(f"      - {desc}... (status: {task.get('t.status', 'N/A')})")
    
    kg.close()


def cleanup_test_data(user_id: str):
    """Clean up test data"""
    from shared.kg_client import KGClient
    
    print("\n" + "="*80)
    print("🧹 Cleaning up test data...")
    print("="*80)
    
    kg = KGClient()
    
    # Delete all nodes related to test user
    query = """
    MATCH (n)
    WHERE n.actor_id = $user_id 
       OR (n.actor_id STARTS WITH "test-")
       OR (n.interaction_id STARTS WITH "interaction-")
       OR (n.memory_id STARTS WITH "memory-")
       OR (n.event_id STARTS WITH "event-")
       OR (n.task_id STARTS WITH "task-")
    DETACH DELETE n
    RETURN count(n) as deleted
    """
    
    try:
        results = kg.execute_query(query, {"user_id": user_id})
        deleted = results[0]['deleted'] if results else 0
        print(f"   ✅ Deleted {deleted} test nodes")
    except Exception as e:
        print(f"   ⚠️  Cleanup error: {e}")
    
    kg.close()


def main():
    """Run all tests"""
    user_id = "test-user-123"
    
    try:
        # Test 1: Manual extraction
        summary1 = test_with_sample_extraction()
        
        print("\n" + "="*80)
        print("⏸️  Pausing before Test 2...")
        print("="*80)
        print("(This allows you to inspect the data in Neo4j Browser if desired)")
        
        # Test 2: Real ingestion
        summary2 = test_with_real_ingestion()
        
        print("\n" + "="*80)
        print("✅ All tests completed!")
        print("="*80)
        
        # Cleanup
        cleanup_test_data(user_id)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    main()

