"""
Add Many More Interactions to Existing People in Knowledge Graph

This script adds a large number of interactions to existing people
to enrich the knowledge graph with more interaction data.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import argparse
import random

# Add parent directory to path so we can import shared
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.kg_client import KGClient


def get_all_people(kg_client: KGClient, user_id: str):
    """Get all people the user has relationships with"""
    query = """
    MATCH (user:Actor {actor_id: $user_id, kind: "user"})-[:HAS_RELATIONSHIP]->(rel:Relationship)-[:WITH]->(person:Actor {kind: "person"})
    RETURN person.actor_id AS person_id,
           person.name AS name,
           rel.relationship_type AS relationship_type,
           rel.strength AS strength
    ORDER BY person.name
    """
    
    results = kg_client.execute_query(query, {"user_id": user_id})
    return results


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


def add_interactions_for_person(kg_client: KGClient, user_id: str, person_id: str,
                                person_name: str, relationship_type: str,
                                base_strength: float, count: int = 100,
                                days_back: int = 180):
    """
    Add many interactions for a person
    
    Args:
        kg_client: Knowledge graph client
        user_id: User ID
        person_id: Person ID
        person_name: Person's name (for logging)
        relationship_type: Type of relationship (affects interaction patterns)
        base_strength: Base relationship strength (affects sentiment)
        count: Number of interactions to create
        days_back: How many days back to spread interactions
    """
    now = datetime.now()
    channels = ["chat", "phone", "email", "in_person", "video_call"]
    directions = ["incoming", "outgoing", "mixed"]
    
    # Adjust interaction patterns based on relationship type
    if relationship_type == "family":
        # Family: more frequent, higher sentiment, mix of channels
        channel_weights = [0.3, 0.3, 0.1, 0.2, 0.1]  # More phone/in_person
        base_sentiment = base_strength + 0.1
        direction_weights = [0.3, 0.3, 0.4]  # More mixed
    elif relationship_type == "friend":
        # Friends: frequent, high sentiment, mostly chat/phone
        channel_weights = [0.4, 0.3, 0.1, 0.15, 0.05]
        base_sentiment = base_strength + 0.05
        direction_weights = [0.25, 0.35, 0.4]
    elif relationship_type == "colleague":
        # Colleagues: frequent, neutral sentiment, mostly email/chat/video
        channel_weights = [0.3, 0.05, 0.4, 0.1, 0.15]
        base_sentiment = base_strength
        direction_weights = [0.2, 0.3, 0.5]
    elif relationship_type == "mentor":
        # Mentors: less frequent, positive sentiment, email/video
        channel_weights = [0.1, 0.1, 0.4, 0.1, 0.3]
        base_sentiment = base_strength + 0.2
        direction_weights = [0.4, 0.3, 0.3]
    elif relationship_type == "client":
        # Clients: moderate frequency, neutral-positive, email/video
        channel_weights = [0.2, 0.1, 0.4, 0.1, 0.2]
        base_sentiment = base_strength + 0.1
        direction_weights = [0.3, 0.4, 0.3]
    else:
        # Default: balanced
        channel_weights = [0.25, 0.2, 0.25, 0.15, 0.15]
        base_sentiment = base_strength
        direction_weights = [0.33, 0.33, 0.34]
    
    # Create interactions with realistic distribution
    interactions_created = 0
    for i in range(count):
        # Distribute interactions over time (more recent = more frequent)
        # Use exponential decay: more interactions in recent past
        days_ago = random.expovariate(1.0 / (days_back / 3))  # Lambda = 3/days_back
        days_ago = min(days_ago, days_back)  # Cap at days_back
        
        # Add some randomness to avoid exact patterns
        days_ago += random.uniform(-2, 2)
        days_ago = max(0, min(days_ago, days_back))
        
        timestamp = now - timedelta(days=days_ago)
        
        # Select channel based on weights
        channel = random.choices(channels, weights=channel_weights)[0]
        
        # Select direction based on weights
        direction = random.choices(directions, weights=direction_weights)[0]
        
        # Sentiment varies around base, with some outliers
        sentiment_variation = random.uniform(-0.3, 0.3)
        if random.random() < 0.1:  # 10% chance of outlier
            sentiment_variation = random.uniform(-0.5, 0.5)
        
        sentiment = base_sentiment + sentiment_variation
        sentiment = max(-1.0, min(1.0, sentiment))  # Clamp to [-1, 1]
        
        # Create summary
        summary = f"Interaction with {person_name} via {channel}"
        
        interaction_id = f"interaction-{person_id}-bulk-{i}-{int(timestamp.timestamp())}"
        
        try:
            create_interaction(
                kg_client, interaction_id,
                user_id, person_id,
                timestamp=timestamp,
                channel=channel,
                sentiment=sentiment,
                direction=direction,
                summary=summary
            )
            interactions_created += 1
        except Exception as e:
            print(f"  ⚠️  Error creating interaction {i} for {person_name}: {e}")
            continue
    
    return interactions_created


def add_more_interactions(kg_client: KGClient, user_id: str = "user-001",
                          interactions_per_person: int = 100,
                          days_back: int = 180,
                          min_interactions: int = 50,
                          max_interactions: int = 200):
    """
    Add many more interactions to all existing people
    
    Args:
        kg_client: Knowledge graph client
        user_id: User ID
        interactions_per_person: Base number of interactions per person
        days_back: How many days back to spread interactions
        min_interactions: Minimum interactions per person
        max_interactions: Maximum interactions per person
    """
    print("=" * 80)
    print("📊 Adding More Interactions to Knowledge Graph")
    print("=" * 80)
    
    # Get all existing people
    print(f"\n🔍 Finding all people for user: {user_id}")
    people = get_all_people(kg_client, user_id)
    
    if not people:
        print("  ❌ No people found. Please create people first using create_mock_data.py")
        return
    
    print(f"  ✅ Found {len(people)} people")
    
    # Add interactions for each person
    total_interactions = 0
    random.seed(42)  # For reproducibility
    
    for idx, person in enumerate(people, 1):
        person_id = person['person_id']
        person_name = person['name']
        relationship_type = person.get('relationship_type', 'other')
        strength = person.get('strength', 0.5) or 0.5
        
        # Vary interaction count per person based on relationship strength
        # Stronger relationships get more interactions
        strength_multiplier = 0.5 + (strength * 1.5)  # Range: 0.5 to 2.0
        person_count = int(interactions_per_person * strength_multiplier)
        person_count = max(min_interactions, min(person_count, max_interactions))
        
        print(f"\n[{idx}/{len(people)}] Adding {person_count} interactions for {person_name} ({relationship_type})...")
        
        created = add_interactions_for_person(
            kg_client, user_id, person_id, person_name,
            relationship_type, strength,
            count=person_count,
            days_back=days_back
        )
        
        total_interactions += created
        print(f"  ✅ Created {created} interactions")
    
    print("\n" + "=" * 80)
    print("✅ Interaction addition complete!")
    print("=" * 80)
    print(f"\nSummary:")
    print(f"  - People processed: {len(people)}")
    print(f"  - Total interactions added: {total_interactions}")
    print(f"  - Average per person: {total_interactions / len(people):.1f}")
    print(f"  - Time range: Last {days_back} days")
    print("\nYour knowledge graph now has much more interaction data! 🎉")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Add many more interactions to existing people in the knowledge graph"
    )
    parser.add_argument(
        "--user-id",
        default="user-001",
        help="User ID to add interactions for (default: user-001)"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Base number of interactions per person (default: 100)"
    )
    parser.add_argument(
        "--days-back",
        type=int,
        default=180,
        help="How many days back to spread interactions (default: 180)"
    )
    parser.add_argument(
        "--min",
        type=int,
        default=50,
        help="Minimum interactions per person (default: 50)"
    )
    parser.add_argument(
        "--max",
        type=int,
        default=200,
        help="Maximum interactions per person (default: 200)"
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
    
    # Add interactions
    try:
        add_more_interactions(
            kg_client,
            user_id=args.user_id,
            interactions_per_person=args.count,
            days_back=args.days_back,
            min_interactions=args.min,
            max_interactions=args.max
        )
    except Exception as e:
        print(f"\n❌ Error adding interactions: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        kg_client.close()


if __name__ == "__main__":
    main()

