"""
Test script for KGClient helper methods
"""

import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.kg_client import KGClient


def test_upsert_actor():
    """Test creating/updating Actor nodes"""
    print("\n" + "="*80)
    print("🧪 Testing upsert_actor()")
    print("="*80)
    
    kg = KGClient()
    
    # Test 1: Create User
    print("\n1. Creating User...")
    result = kg.upsert_actor(
        actor_id="test-user-123",
        kind="user",
        name="Test User",
        goals=["Build relationships", "Network"]
    )
    print(f"   ✅ User created: {result}")
    
    # Test 2: Create Person
    print("\n2. Creating Person...")
    result = kg.upsert_actor(
        actor_id="test-person-alice",
        kind="person",
        name="Alice",
        primary_email="alice@example.com",
        labels=["friend", "founder"],
        domains=["personal", "professional"],
        location="NYC"
    )
    print(f"   ✅ Person created: {result}")
    
    # Test 3: Create Organization
    print("\n3. Creating Organization...")
    result = kg.upsert_actor(
        actor_id="test-org-openai",
        kind="organization",
        name="OpenAI",
        domain="openai.com",
        industry="AI"
    )
    print(f"   ✅ Organization created: {result}")
    
    # Verify
    query = """
    MATCH (a:Actor)
    WHERE a.actor_id IN ["test-user-123", "test-person-alice", "test-org-openai"]
    RETURN a.actor_id, a.kind, a.name
    ORDER BY a.kind
    """
    results = kg.execute_query(query)
    print(f"\n   📊 Found {len(results)} actors:")
    for r in results:
        print(f"      - {r['a.kind']}: {r['a.name']} ({r['a.actor_id']})")
    
    kg.close()
    return True


def test_create_relationship():
    """Test creating Relationship nodes"""
    print("\n" + "="*80)
    print("🧪 Testing create_relationship()")
    print("="*80)
    
    kg = KGClient()
    
    # Ensure user and person exist
    kg.upsert_actor("test-user-123", "user", "Test User")
    kg.upsert_actor("test-person-alice", "person", "Alice")
    
    print("\n1. Creating Relationship...")
    result = kg.create_relationship(
        user_id="test-user-123",
        person_id="test-person-alice",
        relationship_id="rel-test-user-alice",
        relationship_type="friend",
        strength=0.8,
        ideal_cadence_days=30,
        last_interaction_at=datetime(2024, 1, 15)
    )
    print(f"   ✅ Relationship created: {result}")
    
    # Verify
    query = """
    MATCH (u:Actor {actor_id: "test-user-123"})-[:HAS_RELATIONSHIP]->(r:Relationship)-[:WITH]->(p:Actor {actor_id: "test-person-alice"})
    RETURN r.relationship_id, r.relationship_type, r.strength, r.ideal_cadence_days
    """
    results = kg.execute_query(query)
    if results:
        r = results[0]
        print(f"\n   📊 Relationship details:")
        print(f"      - Type: {r.get('r.relationship_type')}")
        print(f"      - Strength: {r.get('r.strength')}")
        print(f"      - Cadence: {r.get('r.ideal_cadence_days')} days")
    else:
        print("   ⚠️  Relationship not found!")
    
    kg.close()
    return True


def test_create_interaction():
    """Test creating Interaction nodes"""
    print("\n" + "="*80)
    print("🧪 Testing create_interaction()")
    print("="*80)
    
    kg = KGClient()
    
    # Ensure actors exist
    kg.upsert_actor("test-user-123", "user", "Test User")
    kg.upsert_actor("test-person-alice", "person", "Alice")
    
    print("\n1. Creating Interaction...")
    result = kg.create_interaction(
        interaction_id="interaction-001",
        participant_ids=["test-user-123", "test-person-alice"],
        timestamp=datetime.now(),
        channel="in-person",
        sentiment=0.7,
        summary="Had lunch, discussed AI startups",
        direction="mixed"
    )
    print(f"   ✅ Interaction created: {result}")
    
    # Verify
    query = """
    MATCH (i:Interaction {interaction_id: "interaction-001"})-[:INVOLVES]->(a:Actor)
    RETURN i.interaction_id, i.channel, i.sentiment, collect(a.name) as participants
    """
    results = kg.execute_query(query)
    if results:
        r = results[0]
        print(f"\n   📊 Interaction details:")
        print(f"      - Channel: {r.get('i.channel')}")
        print(f"      - Sentiment: {r.get('i.sentiment')}")
        print(f"      - Participants: {', '.join(r.get('participants', []))}")
    else:
        print("   ⚠️  Interaction not found!")
    
    kg.close()
    return True


def test_create_memory():
    """Test creating Memory nodes"""
    print("\n" + "="*80)
    print("🧪 Testing create_memory()")
    print("="*80)
    
    kg = KGClient()
    
    # Ensure actors exist
    kg.upsert_actor("test-person-alice", "person", "Alice")
    
    print("\n1. Creating Memory...")
    result = kg.create_memory(
        memory_id="memory-001",
        kind="profile_fact",
        content="Alice just moved to NYC and is working on an AI startup",
        about_actor_ids=["test-person-alice"],
        from_interaction_id="interaction-001",
        salience_score=0.9,
        stability="stable"
    )
    print(f"   ✅ Memory created: {result}")
    
    # Verify
    query = """
    MATCH (m:Memory {memory_id: "memory-001"})-[:ABOUT_ACTOR]->(a:Actor)
    OPTIONAL MATCH (m)-[:FROM_INTERACTION]->(i:Interaction)
    RETURN m.memory_id, m.kind, m.content, a.name as about_actor, i.interaction_id
    """
    results = kg.execute_query(query)
    if results:
        r = results[0]
        print(f"\n   📊 Memory details:")
        print(f"      - Kind: {r.get('m.kind')}")
        print(f"      - About: {r.get('about_actor')}")
        print(f"      - Content: {r.get('m.content')[:50]}...")
        print(f"      - From interaction: {r.get('i.interaction_id')}")
    else:
        print("   ⚠️  Memory not found!")
    
    kg.close()
    return True


def test_create_event():
    """Test creating Event nodes"""
    print("\n" + "="*80)
    print("🧪 Testing create_event()")
    print("="*80)
    
    kg = KGClient()
    
    # Ensure actors exist
    kg.upsert_actor("test-person-alice", "person", "Alice")
    
    print("\n1. Creating Event...")
    result = kg.create_event(
        event_id="event-001",
        type="social",
        title="Alice's Birthday Party",
        date=datetime(2024, 3, 15, 19, 0),
        location="NYC",
        linked_actor_ids=["test-person-alice"]
    )
    print(f"   ✅ Event created: {result}")
    
    # Verify
    query = """
    MATCH (e:Event {event_id: "event-001"})-[:RELATES_TO]->(a:Actor)
    RETURN e.event_id, e.title, e.type, e.date, e.location, a.name as linked_actor
    """
    results = kg.execute_query(query)
    if results:
        r = results[0]
        print(f"\n   📊 Event details:")
        print(f"      - Title: {r.get('e.title')}")
        print(f"      - Type: {r.get('e.type')}")
        print(f"      - Date: {r.get('e.date')}")
        print(f"      - Location: {r.get('e.location')}")
        print(f"      - Linked to: {r.get('linked_actor')}")
    else:
        print("   ⚠️  Event not found!")
    
    kg.close()
    return True


def test_create_task():
    """Test creating Task nodes"""
    print("\n" + "="*80)
    print("🧪 Testing create_task()")
    print("="*80)
    
    kg = KGClient()
    
    # Ensure user and person exist
    kg.upsert_actor("test-user-123", "user", "Test User")
    kg.upsert_actor("test-person-alice", "person", "Alice")
    
    print("\n1. Creating Task...")
    result = kg.create_task(
        task_id="task-001",
        user_id="test-user-123",
        description="Follow up with Alice about her startup",
        status="open",
        due_date=datetime(2024, 2, 1),
        related_actor_id="test-person-alice"
    )
    print(f"   ✅ Task created: {result}")
    
    # Verify
    query = """
    MATCH (u:Actor {actor_id: "test-user-123"})-[:OWES_TASK]->(t:Task {task_id: "task-001"})
    OPTIONAL MATCH (t)-[:RELATES_TO]->(p:Actor)
    RETURN t.task_id, t.description, t.status, t.due_date, p.name as related_person
    """
    results = kg.execute_query(query)
    if results:
        r = results[0]
        print(f"\n   📊 Task details:")
        print(f"      - Description: {r.get('t.description')}")
        print(f"      - Status: {r.get('t.status')}")
        print(f"      - Due date: {r.get('t.due_date')}")
        print(f"      - Related to: {r.get('related_person')}")
    else:
        print("   ⚠️  Task not found!")
    
    kg.close()
    return True


def cleanup_test_data():
    """Remove all test data"""
    print("\n" + "="*80)
    print("🧹 Cleaning up test data...")
    print("="*80)
    
    kg = KGClient()
    
    query = """
    MATCH (n)
    WHERE n.actor_id STARTS WITH "test-" 
       OR n.relationship_id STARTS WITH "rel-test-"
       OR n.interaction_id = "interaction-001"
       OR n.memory_id = "memory-001"
       OR n.event_id = "event-001"
       OR n.task_id = "task-001"
    DETACH DELETE n
    RETURN count(n) as deleted
    """
    
    try:
        results = kg.execute_query(query)
        deleted = results[0]['deleted'] if results else 0
        print(f"   ✅ Deleted {deleted} test nodes")
    except Exception as e:
        print(f"   ⚠️  Cleanup error: {e}")
    
    kg.close()


def main():
    """Run all tests"""
    print("="*80)
    print("🚀 Testing KGClient Helper Methods")
    print("="*80)
    
    try:
        # Run tests
        test_upsert_actor()
        test_create_relationship()
        test_create_interaction()
        test_create_memory()
        test_create_event()
        test_create_task()
        
        print("\n" + "="*80)
        print("✅ All tests completed!")
        print("="*80)
        
        # Clean up test data automatically
        print("\n🧹 Cleaning up test data automatically...")
        cleanup_test_data()
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    main()

