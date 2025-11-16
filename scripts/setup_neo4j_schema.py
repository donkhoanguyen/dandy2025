"""
Neo4j Schema Setup Script
Creates constraints and indexes for the knowledge graph ontology
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import shared
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.kg_client import KGClient


def setup_constraints(kg_client: KGClient):
    """Create unique constraints on node IDs"""
    print("📋 Creating constraints...")
    
    constraints = [
        # Actor constraints
        "CREATE CONSTRAINT actor_id_unique IF NOT EXISTS FOR (a:Actor) REQUIRE a.actor_id IS UNIQUE",
        
        # Relationship constraints
        "CREATE CONSTRAINT relationship_id_unique IF NOT EXISTS FOR (r:Relationship) REQUIRE r.relationship_id IS UNIQUE",
        
        # Interaction constraints
        "CREATE CONSTRAINT interaction_id_unique IF NOT EXISTS FOR (i:Interaction) REQUIRE i.interaction_id IS UNIQUE",
        
        # Memory constraints
        "CREATE CONSTRAINT memory_id_unique IF NOT EXISTS FOR (m:Memory) REQUIRE m.memory_id IS UNIQUE",
        
        # Quest constraints
        "CREATE CONSTRAINT quest_id_unique IF NOT EXISTS FOR (q:Quest) REQUIRE q.quest_id IS UNIQUE",
        
        # Context node constraints
        "CREATE CONSTRAINT event_id_unique IF NOT EXISTS FOR (e:Event) REQUIRE e.event_id IS UNIQUE",
        "CREATE CONSTRAINT topic_id_unique IF NOT EXISTS FOR (t:Topic) REQUIRE t.topic_id IS UNIQUE",
        "CREATE CONSTRAINT interest_id_unique IF NOT EXISTS FOR (i:Interest) REQUIRE i.interest_id IS UNIQUE",
        "CREATE CONSTRAINT task_id_unique IF NOT EXISTS FOR (t:Task) REQUIRE t.task_id IS UNIQUE",
    ]
    
    for constraint in constraints:
        try:
            kg_client.execute_query(constraint)
            print(f"  ✅ {constraint.split('FOR')[0].strip()}")
        except Exception as e:
            # Constraint might already exist, that's okay
            if "already exists" in str(e).lower() or "equivalent" in str(e).lower():
                print(f"  ⚠️  Constraint already exists (skipping)")
            else:
                print(f"  ❌ Error: {e}")


def setup_indexes(kg_client: KGClient):
    """Create indexes for common query patterns"""
    print("\n📊 Creating indexes...")
    
    indexes = [
        # Actor indexes
        "CREATE INDEX actor_kind IF NOT EXISTS FOR (a:Actor) ON (a.kind)",
        "CREATE INDEX actor_name IF NOT EXISTS FOR (a:Actor) ON (a.name)",
        
        # Interaction indexes
        "CREATE INDEX interaction_timestamp IF NOT EXISTS FOR (i:Interaction) ON (i.timestamp)",
        
        # Relationship indexes (for quest generation)
        "CREATE INDEX relationship_next_touchpoint IF NOT EXISTS FOR (r:Relationship) ON (r.next_touchpoint_due_at)",
        "CREATE INDEX relationship_last_interaction IF NOT EXISTS FOR (r:Relationship) ON (r.last_interaction_at)",
        
        # Quest indexes
        "CREATE INDEX quest_status IF NOT EXISTS FOR (q:Quest) ON (q.status)",
        "CREATE INDEX quest_proposed_for IF NOT EXISTS FOR (q:Quest) ON (q.proposed_for)",
        
        # Event indexes
        "CREATE INDEX event_date IF NOT EXISTS FOR (e:Event) ON (e.date)",
        
        # Task indexes
        "CREATE INDEX task_status IF NOT EXISTS FOR (t:Task) ON (t.status)",
        "CREATE INDEX task_due_date IF NOT EXISTS FOR (t:Task) ON (t.due_date)",
    ]
    
    for index in indexes:
        try:
            kg_client.execute_query(index)
            print(f"  ✅ {index.split('FOR')[0].strip()}")
        except Exception as e:
            # Index might already exist, that's okay
            if "already exists" in str(e).lower() or "equivalent" in str(e).lower():
                print(f"  ⚠️  Index already exists (skipping)")
            else:
                print(f"  ❌ Error: {e}")


def verify_setup(kg_client: KGClient):
    """Verify constraints and indexes were created"""
    print("\n🔍 Verifying setup...")
    
    try:
        # Check constraints
        constraints_query = """
        SHOW CONSTRAINTS
        """
        constraints = kg_client.execute_query(constraints_query)
        print(f"  ✅ Found {len(constraints)} constraints")
        
        # Check indexes
        indexes_query = """
        SHOW INDEXES
        """
        indexes = kg_client.execute_query(indexes_query)
        print(f"  ✅ Found {len(indexes)} indexes")
        
        return True
    except Exception as e:
        print(f"  ❌ Verification failed: {e}")
        return False


def main():
    """Main setup function"""
    print("=" * 80)
    print("🚀 Neo4j Schema Setup")
    print("=" * 80)
    
    # Initialize client
    try:
        kg_client = KGClient()
        if not kg_client.test_connection():
            print("❌ Failed to connect to Neo4j. Check your .env file:")
            print("   NEO4J_URI=bolt://...")
            print("   NEO4J_USER=neo4j")
            print("   NEO4J_PASSWORD=...")
            sys.exit(1)
        print("✅ Connected to Neo4j")
    except Exception as e:
        print(f"❌ Connection error: {e}")
        sys.exit(1)
    
    # Setup constraints
    setup_constraints(kg_client)
    
    # Setup indexes
    setup_indexes(kg_client)
    
    # Verify
    if verify_setup(kg_client):
        print("\n" + "=" * 80)
        print("✅ Schema setup complete!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("⚠️  Setup completed with warnings")
        print("=" * 80)
    
    kg_client.close()


if __name__ == "__main__":
    main()

