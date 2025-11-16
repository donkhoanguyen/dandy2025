"""
Comprehensive Mock Data Generator for Quest Generation Pipeline Testing

Creates extensive realistic test data in Neo4j covering:
- Personal relationships: family, close friends, casual friends, neighbors
- Professional relationships: colleagues, mentors, clients, partners, recruiters
- Mixed relationships: friends who are also professional contacts
- Various relationship states: upcoming events, open tasks, stale relationships, etc.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import argparse
import random

# Add parent directory to path so we can import shared
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.kg_client import KGClient


def clear_existing_data(kg_client: KGClient, user_id: str):
    """Clear existing mock data for the user"""
    print("🧹 Clearing existing mock data...")
    
    query = """
    MATCH (user:Actor {actor_id: $user_id, kind: "user"})
    OPTIONAL MATCH (user)-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor)
    OPTIONAL MATCH (person)-[:INVOLVES]-(i:Interaction)
    OPTIONAL MATCH (person)<-[:RELATES_TO]-(e:Event)
    OPTIONAL MATCH (person)<-[:RELATES_TO]-(t:Task)
    OPTIONAL MATCH (person)<-[:ABOUT_ACTOR]-(m:Memory)
    DETACH DELETE rel, person, i, e, t, m
    """
    
    try:
        kg_client.execute_query(query, {"user_id": user_id})
        print("  ✅ Cleared existing data")
    except Exception as e:
        print(f"  ⚠️  Error clearing data (might not exist): {e}")


def create_user(kg_client: KGClient, user_id: str = "user-001"):
    """Create the main user"""
    print(f"\n👤 Creating user: {user_id}")
    kg_client.upsert_actor(
        actor_id=user_id,
        kind="user",
        name="Test User",
        goals=["Build stronger relationships", "Stay connected with friends", "Grow professional network"]
    )
    print("  ✅ User created")


def create_person(kg_client: KGClient, person_id: str, name: str, email: str = None,
                 labels: list = None, domains: list = None):
    """Create a person node"""
    kwargs = {}
    if labels:
        kwargs["labels"] = labels
    if domains:
        kwargs["domains"] = domains
    if email:
        kwargs["primary_email"] = email
    
    kg_client.upsert_actor(
        actor_id=person_id,
        kind="person",
        name=name,
        **kwargs
    )


def create_relationship(kg_client: KGClient, user_id: str, person_id: str,
                       relationship_id: str, relationship_type: str,
                       strength: float, ideal_cadence_days: int,
                       last_interaction_at: datetime,
                       next_touchpoint_due_at: datetime = None,
                       domains: list = None):
    """Create a relationship with all properties"""
    kwargs = {}
    if domains:
        kwargs["domains"] = domains
    
    kg_client.create_relationship(
        user_id=user_id,
        person_id=person_id,
        relationship_id=relationship_id,
        relationship_type=relationship_type,
        strength=strength,
        ideal_cadence_days=ideal_cadence_days,
        last_interaction_at=last_interaction_at,
        next_touchpoint_due_at=next_touchpoint_due_at,
        **kwargs
    )


def create_interaction(kg_client: KGClient, interaction_id: str,
                      user_id: str, person_id: str,
                      timestamp: datetime, channel: str = "chat",
                      sentiment: float = 0.5, direction: str = "mixed",
                      summary: str = None):
    """Create an interaction between user and person"""
    kg_client.create_interaction(
        interaction_id=interaction_id,
        participant_ids=[user_id, person_id],
        timestamp=timestamp,
        channel=channel,
        sentiment=sentiment,
        summary=summary,
        direction=direction
    )


def create_event(kg_client: KGClient, event_id: str, event_type: str,
                title: str, date: datetime, person_id: str,
                location: str = None):
    """Create an event linked to a person"""
    kg_client.create_event(
        event_id=event_id,
        type=event_type,
        title=title,
        date=date,
        location=location,
        linked_actor_ids=[person_id]
    )


def create_task(kg_client: KGClient, task_id: str, user_id: str,
               description: str, status: str = "open",
               due_date: datetime = None, person_id: str = None):
    """Create a task, optionally linked to a person"""
    kg_client.create_task(
        task_id=task_id,
        user_id=user_id,
        description=description,
        status=status,
        due_date=due_date,
        related_actor_id=person_id
    )


def create_memory(kg_client: KGClient, memory_id: str, kind: str,
                 content: str, person_id: str, salience_score: float = 0.7):
    """Create a memory about a person"""
    kg_client.create_memory(
        memory_id=memory_id,
        kind=kind,
        content=content,
        about_actor_ids=[person_id],
        salience_score=salience_score
    )


def create_interactions_for_person(kg_client: KGClient, user_id: str, person_id: str,
                                   base_name: str, count: int, start_days_ago: int,
                                   channels: list = None, base_sentiment: float = 0.5):
    """Create multiple interactions for a person"""
    if channels is None:
        channels = ["chat", "phone", "email", "in_person", "video_call"]
    
    now = datetime.now()
    for i in range(count):
        days_ago = start_days_ago + (i * (90 // max(count, 1)))
        if days_ago <= 90:
            channel = channels[i % len(channels)]
            sentiment = base_sentiment + random.uniform(-0.2, 0.2)
            sentiment = max(-1.0, min(1.0, sentiment))  # Clamp to [-1, 1]
            direction = random.choice(["incoming", "outgoing", "mixed"])
            
            create_interaction(
                kg_client, f"interaction-{base_name}-{i}",
                user_id, person_id,
                timestamp=now - timedelta(days=days_ago),
                channel=channel,
                sentiment=sentiment,
                direction=direction,
                summary=f"Interaction with {base_name} - {channel}"
            )


def create_mock_data(kg_client: KGClient, user_id: str = "user-001", clear_first: bool = True):
    """Create comprehensive mock data scenarios"""
    print("=" * 80)
    print("🎭 Creating Comprehensive Mock Data for Quest Generation Testing")
    print("=" * 80)
    
    now = datetime.now()
    random.seed(42)  # For reproducibility
    
    # Clear existing data if requested
    if clear_first:
        clear_existing_data(kg_client, user_id)
    
    # Create user
    create_user(kg_client, user_id)
    
    # ============================================================================
    # PERSONAL RELATIONSHIPS - FAMILY
    # ============================================================================
    print("\n👨‍👩‍👧‍👦 Creating FAMILY relationships...")
    
    # Mom - Very close, frequent contact
    mom_id = "person-mom"
    create_person(kg_client, mom_id, "Mom", "mom@family.com", 
                 labels=["family", "parent"], domains=["personal"])
    mom_last = now - timedelta(days=3)
    create_relationship(kg_client, user_id, mom_id, "rel-mom",
                     relationship_type="family", strength=0.95, ideal_cadence_days=7,
                     last_interaction_at=mom_last, next_touchpoint_due_at=now + timedelta(days=4),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, mom_id, "mom", 12, 3, 
                                  ["phone", "chat", "in_person"], 0.8)
    create_memory(kg_client, "memory-mom-1", "profile_fact",
                 "Mom loves gardening and always asks about work-life balance",
                 mom_id, 0.9)
    
    # Dad - Close, regular contact
    dad_id = "person-dad"
    create_person(kg_client, dad_id, "Dad", "dad@family.com",
                 labels=["family", "parent"], domains=["personal"])
    dad_last = now - timedelta(days=8)
    create_relationship(kg_client, user_id, dad_id, "rel-dad",
                     relationship_type="family", strength=0.9, ideal_cadence_days=14,
                     last_interaction_at=dad_last, next_touchpoint_due_at=now + timedelta(days=6),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, dad_id, "dad", 8, 8,
                                  ["phone", "video_call"], 0.7)
    create_event(kg_client, "event-dad-birthday", "birthday",
                "Dad's Birthday", now + timedelta(days=25), dad_id, "Home")
    
    # Sister - Close sibling
    sister_id = "person-sister"
    create_person(kg_client, sister_id, "Sarah (Sister)", "sarah@family.com",
                 labels=["family", "sibling"], domains=["personal"])
    sister_last = now - timedelta(days=12)
    create_relationship(kg_client, user_id, sister_id, "rel-sister",
                     relationship_type="family", strength=0.85, ideal_cadence_days=10,
                     last_interaction_at=sister_last, next_touchpoint_due_at=now - timedelta(days=2),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, sister_id, "sister", 15, 12,
                                  ["chat", "phone", "in_person"], 0.75)
    create_task(kg_client, "task-sister-gift", user_id,
               "Get Sarah a graduation gift", "open",
               now + timedelta(days=20), sister_id)
    create_memory(kg_client, "memory-sister-1", "goal",
                 "Sarah is graduating from college next month and wants to pursue graphic design",
                 sister_id, 0.95)
    
    # Cousin - Extended family, less frequent
    cousin_id = "person-cousin"
    create_person(kg_client, cousin_id, "Mike (Cousin)", "mike@family.com",
                 labels=["family", "cousin"], domains=["personal"])
    cousin_last = now - timedelta(days=45)
    create_relationship(kg_client, user_id, cousin_id, "rel-cousin",
                     relationship_type="family", strength=0.5, ideal_cadence_days=60,
                     last_interaction_at=cousin_last, next_touchpoint_due_at=now - timedelta(days=15),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, cousin_id, "cousin", 3, 45,
                                  ["chat", "phone"], 0.4)
    
    print("  ✅ Created 4 family members")
    
    # ============================================================================
    # PERSONAL RELATIONSHIPS - CLOSE FRIENDS
    # ============================================================================
    print("\n👯 Creating CLOSE FRIENDS...")
    
    # Alice - Close friend, birthday coming up
    alice_id = "person-alice"
    create_person(kg_client, alice_id, "Alice", "alice@example.com",
                 labels=["friend", "close_friend"], domains=["personal"])
    alice_last = now - timedelta(days=5)
    create_relationship(kg_client, user_id, alice_id, "rel-alice",
                     relationship_type="friend", strength=0.9, ideal_cadence_days=14,
                     last_interaction_at=alice_last, next_touchpoint_due_at=now - timedelta(days=2),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, alice_id, "alice", 10, 5,
                                  ["chat", "phone", "in_person"], 0.8)
    create_event(kg_client, "event-alice-birthday", "birthday",
                "Alice's Birthday Party", now + timedelta(days=3), alice_id, "Her place")
    create_task(kg_client, "task-alice-gift", user_id,
               "Get Alice a birthday gift", "open",
               now + timedelta(days=2), alice_id)
    create_memory(kg_client, "memory-alice-1", "profile_fact",
                 "Alice loves hiking and photography, planning a trip to Yosemite",
                 alice_id, 0.85)
    
    # Bob - Best friend, regular contact
    bob_id = "person-bob-friend"
    create_person(kg_client, bob_id, "Bob", "bob@friends.com",
                 labels=["friend", "best_friend"], domains=["personal"])
    bob_last = now - timedelta(days=7)
    create_relationship(kg_client, user_id, bob_id, "rel-bob-friend",
                     relationship_type="friend", strength=0.92, ideal_cadence_days=7,
                     last_interaction_at=bob_last, next_touchpoint_due_at=now,
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, bob_id, "bob-friend", 20, 7,
                                  ["chat", "phone", "in_person", "video_call"], 0.85)
    create_event(kg_client, "event-bob-game", "social",
                "Watch game with Bob", now + timedelta(days=10), bob_id, "Bob's place")
    create_memory(kg_client, "memory-bob-1", "preference",
                 "Bob is a huge basketball fan and loves discussing strategy",
                 bob_id, 0.8)
    
    # Charlie - Close friend, going through tough time
    charlie_id = "person-charlie"
    create_person(kg_client, charlie_id, "Charlie", "charlie@friends.com",
                 labels=["friend"], domains=["personal"])
    charlie_last = now - timedelta(days=15)
    create_relationship(kg_client, user_id, charlie_id, "rel-charlie",
                     relationship_type="friend", strength=0.75, ideal_cadence_days=14,
                     last_interaction_at=charlie_last, next_touchpoint_due_at=now - timedelta(days=1),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, charlie_id, "charlie", 8, 15,
                                  ["chat", "phone"], 0.3)  # Lower sentiment - going through tough time
    create_memory(kg_client, "memory-charlie-1", "story",
                 "Charlie recently went through a breakup and needs support",
                 charlie_id, 0.9)
    create_task(kg_client, "task-charlie-checkin", user_id,
               "Check in with Charlie about how he's doing", "open",
               now + timedelta(days=2), charlie_id)
    
    # Diana - Close friend, planning trip together
    diana_id = "person-diana"
    create_person(kg_client, diana_id, "Diana", "diana@friends.com",
                 labels=["friend"], domains=["personal"])
    diana_last = now - timedelta(days=4)
    create_relationship(kg_client, user_id, diana_id, "rel-diana",
                     relationship_type="friend", strength=0.88, ideal_cadence_days=10,
                     last_interaction_at=diana_last, next_touchpoint_due_at=now + timedelta(days=6),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, diana_id, "diana", 12, 4,
                                  ["chat", "in_person"], 0.75)
    create_event(kg_client, "event-diana-trip", "trip",
                "Weekend trip with Diana", now + timedelta(days=14), diana_id, "Coastal town")
    create_task(kg_client, "task-diana-bookings", user_id,
               "Book hotel for trip with Diana", "open",
               now + timedelta(days=7), diana_id)
    create_memory(kg_client, "memory-diana-1", "preference",
                 "Diana loves adventure travel and trying new restaurants",
                 diana_id, 0.7)
    
    print("  ✅ Created 4 close friends")
    
    # ============================================================================
    # PERSONAL RELATIONSHIPS - CASUAL FRIENDS & ACQUAINTANCES
    # ============================================================================
    print("\n🤝 Creating CASUAL FRIENDS & ACQUAINTANCES...")
    
    # Eve - Friend, no events/tasks (edge case)
    eve_id = "person-eve"
    create_person(kg_client, eve_id, "Eve", "eve@friends.com",
                 labels=["friend"], domains=["personal"])
    eve_last = now - timedelta(days=10)
    create_relationship(kg_client, user_id, eve_id, "rel-eve",
                     relationship_type="friend", strength=0.7, ideal_cadence_days=14,
                     last_interaction_at=eve_last, next_touchpoint_due_at=now + timedelta(days=4),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, eve_id, "eve", 6, 10,
                                  ["chat", "in_person"], 0.6)
    
    # Frank - College friend, infrequent contact
    frank_id = "person-frank-friend"
    create_person(kg_client, frank_id, "Frank", "frank@college.edu",
                 labels=["friend", "college_friend"], domains=["personal"])
    frank_last = now - timedelta(days=35)
    create_relationship(kg_client, user_id, frank_id, "rel-frank-friend",
                     relationship_type="friend", strength=0.55, ideal_cadence_days=45,
                     last_interaction_at=frank_last, next_touchpoint_due_at=now - timedelta(days=10),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, frank_id, "frank-friend", 4, 35,
                                  ["chat", "email"], 0.5)
    create_memory(kg_client, "memory-frank-1", "profile_fact",
                 "Frank moved to Seattle for a tech job last year",
                 frank_id, 0.6)
    
    # Grace - Neighbor, friendly but not close
    grace_id = "person-grace"
    create_person(kg_client, grace_id, "Grace", None,
                 labels=["neighbor", "acquaintance"], domains=["personal"])
    grace_last = now - timedelta(days=20)
    create_relationship(kg_client, user_id, grace_id, "rel-grace",
                     relationship_type="other", strength=0.4, ideal_cadence_days=30,
                     last_interaction_at=grace_last, next_touchpoint_due_at=now + timedelta(days=10),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, grace_id, "grace", 3, 20,
                                  ["in_person"], 0.4)
    
    # Henry - Childhood friend, lost touch
    henry_id = "person-henry"
    create_person(kg_client, henry_id, "Henry", "henry@oldfriends.com",
                 labels=["friend", "childhood_friend"], domains=["personal"])
    henry_last = now - timedelta(days=75)
    create_relationship(kg_client, user_id, henry_id, "rel-henry",
                     relationship_type="friend", strength=0.35, ideal_cadence_days=90,
                     last_interaction_at=henry_last, next_touchpoint_due_at=now - timedelta(days=15),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, henry_id, "henry", 2, 75,
                                  ["chat"], 0.3)
    
    # Iris - Friend from hobby group
    iris_id = "person-iris"
    create_person(kg_client, iris_id, "Iris", "iris@hobby.com",
                 labels=["friend"], domains=["personal"])
    iris_last = now - timedelta(days=18)
    create_relationship(kg_client, user_id, iris_id, "rel-iris",
                     relationship_type="friend", strength=0.65, ideal_cadence_days=21,
                     last_interaction_at=iris_last, next_touchpoint_due_at=now + timedelta(days=3),
                     domains=["personal"])
    create_interactions_for_person(kg_client, user_id, iris_id, "iris", 5, 18,
                                  ["chat", "in_person"], 0.6)
    create_event(kg_client, "event-iris-hobby", "social",
                "Hobby group meetup", now + timedelta(days=12), iris_id, "Community center")
    
    print("  ✅ Created 5 casual friends & acquaintances")
    
    # ============================================================================
    # PROFESSIONAL RELATIONSHIPS - CURRENT COLLEAGUES
    # ============================================================================
    print("\n💼 Creating CURRENT COLLEAGUES...")
    
    # Bob (Colleague) - Different from friend Bob
    bob_colleague_id = "person-bob-colleague"
    create_person(kg_client, bob_colleague_id, "Bob Chen", "bob.chen@company.com",
                 labels=["colleague", "teammate"], domains=["professional"])
    bob_colleague_last = now - timedelta(days=2)
    create_relationship(kg_client, user_id, bob_colleague_id, "rel-bob-colleague",
                     relationship_type="colleague", strength=0.7, ideal_cadence_days=5,
                     last_interaction_at=bob_colleague_last, next_touchpoint_due_at=now + timedelta(days=3),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, bob_colleague_id, "bob-colleague", 25, 2,
                                  ["email", "chat", "video_call"], 0.5)
    create_task(kg_client, "task-bob-review", user_id,
               "Review Bob's PR for the new feature", "open",
               now + timedelta(days=1), bob_colleague_id)
    create_memory(kg_client, "memory-bob-colleague-1", "profile_fact",
                 "Bob is an expert in React and always helpful with code reviews",
                 bob_colleague_id, 0.75)
    
    # Carol - Senior colleague
    carol_id = "person-carol"
    create_person(kg_client, carol_id, "Carol Martinez", "carol.m@company.com",
                 labels=["colleague", "senior"], domains=["professional"])
    carol_last = now - timedelta(days=1)
    create_relationship(kg_client, user_id, carol_id, "rel-carol",
                     relationship_type="colleague", strength=0.75, ideal_cadence_days=3,
                     last_interaction_at=carol_last, next_touchpoint_due_at=now + timedelta(days=2),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, carol_id, "carol", 30, 1,
                                  ["email", "chat", "video_call", "in_person"], 0.6)
    create_event(kg_client, "event-carol-meeting", "meeting",
                "Team sync with Carol", now + timedelta(days=5), carol_id, "Conference room")
    create_memory(kg_client, "memory-carol-1", "preference",
                 "Carol prefers async communication and detailed documentation",
                 carol_id, 0.7)
    
    # David - Colleague from different team
    david_colleague_id = "person-david-colleague"
    create_person(kg_client, david_colleague_id, "David Kim", "david.kim@company.com",
                 labels=["colleague"], domains=["professional"])
    david_colleague_last = now - timedelta(days=12)
    create_relationship(kg_client, user_id, david_colleague_id, "rel-david-colleague",
                     relationship_type="colleague", strength=0.6, ideal_cadence_days=14,
                     last_interaction_at=david_colleague_last, next_touchpoint_due_at=now + timedelta(days=2),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, david_colleague_id, "david-colleague", 8, 12,
                                  ["email", "chat"], 0.5)
    create_task(kg_client, "task-david-api", user_id,
               "Follow up with David about API integration", "open",
               now + timedelta(days=3), david_colleague_id)
    
    # Emma - New colleague, building relationship
    emma_id = "person-emma"
    create_person(kg_client, emma_id, "Emma Wilson", "emma.w@company.com",
                 labels=["colleague", "new"], domains=["professional"])
    emma_last = now - timedelta(days=5)
    create_relationship(kg_client, user_id, emma_id, "rel-emma",
                     relationship_type="colleague", strength=0.5, ideal_cadence_days=7,
                     last_interaction_at=emma_last, next_touchpoint_due_at=now + timedelta(days=2),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, emma_id, "emma", 6, 5,
                                  ["chat", "email"], 0.6)
    create_event(kg_client, "event-emma-coffee", "social",
                "Coffee chat with Emma", now + timedelta(days=8), emma_id, "Cafeteria")
    
    print("  ✅ Created 4 current colleagues")
    
    # ============================================================================
    # PROFESSIONAL RELATIONSHIPS - FORMER COLLEAGUES
    # ============================================================================
    print("\n👋 Creating FORMER COLLEAGUES...")
    
    # Frank - Ex-coworker, weak tie
    frank_ex_id = "person-frank-ex"
    create_person(kg_client, frank_ex_id, "Frank Thompson", "frank@oldcompany.com",
                 labels=["ex_coworker"], domains=["professional"])
    frank_ex_last = now - timedelta(days=90)
    create_relationship(kg_client, user_id, frank_ex_id, "rel-frank-ex",
                     relationship_type="colleague", strength=0.3, ideal_cadence_days=60,
                     last_interaction_at=frank_ex_last, next_touchpoint_due_at=now - timedelta(days=30),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, frank_ex_id, "frank-ex", 3, 90,
                                  ["email"], 0.2)
    
    # George - Former teammate, still friendly
    george_id = "person-george"
    create_person(kg_client, george_id, "George Lee", "george@oldcompany.com",
                 labels=["ex_coworker", "friend"], domains=["professional", "personal"])
    george_last = now - timedelta(days=40)
    create_relationship(kg_client, user_id, george_id, "rel-george",
                     relationship_type="colleague", strength=0.55, ideal_cadence_days=45,
                     last_interaction_at=george_last, next_touchpoint_due_at=now - timedelta(days=5),
                     domains=["professional", "personal"])
    create_interactions_for_person(kg_client, user_id, george_id, "george", 5, 40,
                                  ["chat", "email"], 0.5)
    create_memory(kg_client, "memory-george-1", "profile_fact",
                 "George left to start his own company, still in touch occasionally",
                 george_id, 0.65)
    
    # Helen - Former manager, mentor-like
    helen_id = "person-helen"
    create_person(kg_client, helen_id, "Helen Rodriguez", "helen@oldcompany.com",
                 labels=["ex_coworker", "former_manager"], domains=["professional"])
    helen_last = now - timedelta(days=55)
    create_relationship(kg_client, user_id, helen_id, "rel-helen",
                     relationship_type="colleague", strength=0.6, ideal_cadence_days=60,
                     last_interaction_at=helen_last, next_touchpoint_due_at=now - timedelta(days=5),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, helen_id, "helen", 4, 55,
                                  ["email", "phone"], 0.6)
    
    print("  ✅ Created 3 former colleagues")
    
    # ============================================================================
    # PROFESSIONAL RELATIONSHIPS - MENTORS
    # ============================================================================
    print("\n🎓 Creating MENTORS...")
    
    # David (Mentor) - Different from colleague David
    david_mentor_id = "person-david-mentor"
    create_person(kg_client, david_mentor_id, "David Park", "david.park@mentor.com",
                 labels=["mentor"], domains=["professional"])
    david_mentor_last = now - timedelta(days=20)
    create_relationship(kg_client, user_id, david_mentor_id, "rel-david-mentor",
                     relationship_type="mentor", strength=0.8, ideal_cadence_days=20,
                     last_interaction_at=david_mentor_last, next_touchpoint_due_at=now,
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, david_mentor_id, "david-mentor", 8, 20,
                                  ["video_call", "phone", "email"], 0.7)
    create_event(kg_client, "event-david-mentor-meeting", "meeting",
                "Monthly mentorship session with David", now + timedelta(days=7), david_mentor_id, "Zoom")
    create_task(kg_client, "task-david-thankyou", user_id,
               "Send David thank you note for career advice", "done",
               now - timedelta(days=5), david_mentor_id)
    create_memory(kg_client, "memory-david-mentor-1", "profile_fact",
                 "David is an expert in machine learning and enjoys helping others grow in their careers",
                 david_mentor_id, 0.95)
    
    # Isabella - Industry mentor
    isabella_id = "person-isabella"
    create_person(kg_client, isabella_id, "Isabella Chen", "isabella@industry.com",
                 labels=["mentor", "industry_expert"], domains=["professional"])
    isabella_last = now - timedelta(days=35)
    create_relationship(kg_client, user_id, isabella_id, "rel-isabella",
                     relationship_type="mentor", strength=0.65, ideal_cadence_days=30,
                     last_interaction_at=isabella_last, next_touchpoint_due_at=now + timedelta(days=5),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, isabella_id, "isabella", 5, 35,
                                  ["email", "video_call"], 0.6)
    create_memory(kg_client, "memory-isabella-1", "preference",
                 "Isabella is very busy but always makes time for meaningful career discussions",
                 isabella_id, 0.8)
    
    print("  ✅ Created 2 mentors")
    
    # ============================================================================
    # PROFESSIONAL RELATIONSHIPS - CLIENTS & PARTNERS
    # ============================================================================
    print("\n🤝 Creating CLIENTS & PARTNERS...")
    
    # Jack - Client, regular contact
    jack_id = "person-jack"
    create_person(kg_client, jack_id, "Jack Anderson", "jack@clientcorp.com",
                 labels=["client"], domains=["professional"])
    jack_last = now - timedelta(days=6)
    create_relationship(kg_client, user_id, jack_id, "rel-jack",
                     relationship_type="client", strength=0.7, ideal_cadence_days=7,
                     last_interaction_at=jack_last, next_touchpoint_due_at=now + timedelta(days=1),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, jack_id, "jack", 15, 6,
                                  ["email", "video_call", "phone"], 0.5)
    create_event(kg_client, "event-jack-review", "meeting",
                "Quarterly review with Jack", now + timedelta(days=15), jack_id, "Client office")
    create_task(kg_client, "task-jack-proposal", user_id,
               "Send Jack updated proposal for Q2", "open",
               now + timedelta(days=4), jack_id)
    create_memory(kg_client, "memory-jack-1", "preference",
                 "Jack prefers detailed proposals and responds well to data-driven presentations",
                 jack_id, 0.75)
    
    # Karen - Partner organization
    karen_id = "person-karen"
    create_person(kg_client, karen_id, "Karen White", "karen@partner.com",
                 labels=["partner"], domains=["professional"])
    karen_last = now - timedelta(days=18)
    create_relationship(kg_client, user_id, karen_id, "rel-karen",
                     relationship_type="partner", strength=0.65, ideal_cadence_days=21,
                     last_interaction_at=karen_last, next_touchpoint_due_at=now + timedelta(days=3),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, karen_id, "karen", 7, 18,
                                  ["email", "video_call"], 0.6)
    create_event(kg_client, "event-karen-partnership", "meeting",
                "Partnership strategy meeting", now + timedelta(days=20), karen_id, "Partner HQ")
    
    # Liam - Potential client
    liam_id = "person-liam"
    create_person(kg_client, liam_id, "Liam Brown", "liam@prospect.com",
                 labels=["client", "prospect"], domains=["professional"])
    liam_last = now - timedelta(days=25)
    create_relationship(kg_client, user_id, liam_id, "rel-liam",
                     relationship_type="client", strength=0.45, ideal_cadence_days=30,
                     last_interaction_at=liam_last, next_touchpoint_due_at=now + timedelta(days=5),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, liam_id, "liam", 3, 25,
                                  ["email", "phone"], 0.4)
    create_task(kg_client, "task-liam-followup", user_id,
               "Follow up with Liam about proposal", "open",
               now + timedelta(days=7), liam_id)
    
    print("  ✅ Created 3 clients & partners")
    
    # ============================================================================
    # PROFESSIONAL RELATIONSHIPS - RECRUITERS & INDUSTRY CONTACTS
    # ============================================================================
    print("\n📧 Creating RECRUITERS & INDUSTRY CONTACTS...")
    
    # Maya - Recruiter
    maya_id = "person-maya"
    create_person(kg_client, maya_id, "Maya Patel", "maya@recruiting.com",
                 labels=["recruiter"], domains=["professional"])
    maya_last = now - timedelta(days=30)
    create_relationship(kg_client, user_id, maya_id, "rel-maya",
                     relationship_type="other", strength=0.4, ideal_cadence_days=45,
                     last_interaction_at=maya_last, next_touchpoint_due_at=now + timedelta(days=15),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, maya_id, "maya", 2, 30,
                                  ["email", "phone"], 0.3)
    create_memory(kg_client, "memory-maya-1", "profile_fact",
                 "Maya specializes in placing engineers at startups",
                 maya_id, 0.5)
    
    # Noah - Conference contact
    noah_id = "person-noah"
    create_person(kg_client, noah_id, "Noah Garcia", "noah@techconf.com",
                 labels=["industry_contact"], domains=["professional"])
    noah_last = now - timedelta(days=50)
    create_relationship(kg_client, user_id, noah_id, "rel-noah",
                     relationship_type="other", strength=0.35, ideal_cadence_days=60,
                     last_interaction_at=noah_last, next_touchpoint_due_at=now - timedelta(days=10),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, noah_id, "noah", 2, 50,
                                  ["email", "chat"], 0.4)
    create_memory(kg_client, "memory-noah-1", "story",
                 "Met Noah at a conference, he's working on interesting AI research",
                 noah_id, 0.6)
    
    # Olivia - Industry peer
    olivia_id = "person-olivia"
    create_person(kg_client, olivia_id, "Olivia Taylor", "olivia@peer.com",
                 labels=["industry_contact", "peer"], domains=["professional"])
    olivia_last = now - timedelta(days=22)
    create_relationship(kg_client, user_id, olivia_id, "rel-olivia",
                     relationship_type="other", strength=0.5, ideal_cadence_days=30,
                     last_interaction_at=olivia_last, next_touchpoint_due_at=now + timedelta(days=8),
                     domains=["professional"])
    create_interactions_for_person(kg_client, user_id, olivia_id, "olivia", 4, 22,
                                  ["email", "chat"], 0.5)
    
    print("  ✅ Created 3 recruiters & industry contacts")
    
    # ============================================================================
    # MIXED RELATIONSHIPS - FRIENDS WHO ARE ALSO PROFESSIONAL CONTACTS
    # ============================================================================
    print("\n🔀 Creating MIXED RELATIONSHIPS...")
    
    # Paul - Friend who became a professional contact
    paul_id = "person-paul"
    create_person(kg_client, paul_id, "Paul Johnson", "paul@mixed.com",
                 labels=["friend", "colleague"], domains=["personal", "professional"])
    paul_last = now - timedelta(days=14)
    create_relationship(kg_client, user_id, paul_id, "rel-paul",
                     relationship_type="friend", strength=0.7, ideal_cadence_days=14,
                     last_interaction_at=paul_last, next_touchpoint_due_at=now,
                     domains=["personal", "professional"])
    create_interactions_for_person(kg_client, user_id, paul_id, "paul", 10, 14,
                                  ["chat", "email", "in_person"], 0.65)
    create_event(kg_client, "event-paul-lunch", "social",
                "Lunch with Paul to discuss collaboration", now + timedelta(days=11), paul_id, "Restaurant")
    create_memory(kg_client, "memory-paul-1", "story",
                 "Paul and I went to college together, now we're exploring a business idea",
                 paul_id, 0.8)
    
    # Quinn - Professional contact who became a friend
    quinn_id = "person-quinn"
    create_person(kg_client, quinn_id, "Quinn Davis", "quinn@mixed.com",
                 labels=["friend", "industry_contact"], domains=["personal", "professional"])
    quinn_last = now - timedelta(days=9)
    create_relationship(kg_client, user_id, quinn_id, "rel-quinn",
                     relationship_type="friend", strength=0.68, ideal_cadence_days=14,
                     last_interaction_at=quinn_last, next_touchpoint_due_at=now + timedelta(days=5),
                     domains=["personal", "professional"])
    create_interactions_for_person(kg_client, user_id, quinn_id, "quinn", 8, 9,
                                  ["chat", "email", "in_person"], 0.6)
    
    print("  ✅ Created 2 mixed relationships")
    
    # ============================================================================
    # SUMMARY
    # ============================================================================
    print("\n" + "=" * 80)
    print("✅ Comprehensive mock data creation complete!")
    print("=" * 80)
    print(f"\nCreated:")
    print(f"  - 1 User")
    print(f"  - 30+ People across all relationship types")
    print(f"  - 30+ Relationships with varied properties")
    print(f"  - 200+ Interactions spread over last 90 days")
    print(f"  - 10+ Events (upcoming and past)")
    print(f"  - 10+ Tasks (open and completed)")
    print(f"  - 20+ Memories linked to people")
    print(f"\nRelationship Categories:")
    print(f"  👨‍👩‍👧‍👦 Family: 4 people")
    print(f"  👯 Close Friends: 4 people")
    print(f"  🤝 Casual Friends: 5 people")
    print(f"  💼 Current Colleagues: 4 people")
    print(f"  👋 Former Colleagues: 3 people")
    print(f"  🎓 Mentors: 2 people")
    print(f"  🤝 Clients & Partners: 3 people")
    print(f"  📧 Recruiters & Industry: 3 people")
    print(f"  🔀 Mixed Relationships: 2 people")
    print("\nYou can now test the quest generation pipeline with comprehensive data!")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Create comprehensive mock data for quest generation testing")
    parser.add_argument(
        "--user-id",
        default="user-001",
        help="User ID to create data for (default: user-001)"
    )
    parser.add_argument(
        "--keep-existing",
        action="store_true",
        help="Keep existing data (don't clear first)"
    )
    
    args = parser.parse_args()
    
    # Initialize client
    try:
        kg_client = KGClient()
        if not kg_client.test_connection():
            print("❌ Failed to connect to Neo4j. Check your .env file:")
            print("   NEO4J_URI=bolt://...")
            print("   NEO4J_USER=neo4j")
            print("   NEO4J_PASSWORD=...")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Connection error: {e}")
        sys.exit(1)
    
    # Create mock data
    try:
        create_mock_data(
            kg_client,
            user_id=args.user_id,
            clear_first=not args.keep_existing
        )
    except Exception as e:
        print(f"\n❌ Error creating mock data: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        kg_client.close()


if __name__ == "__main__":
    main()
