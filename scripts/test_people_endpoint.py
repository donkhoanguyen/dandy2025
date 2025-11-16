"""
Test the /people API endpoint directly
"""

import sys
import json
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import the endpoint function directly
from main import get_people


async def test_people_endpoint():
    """Test the /people endpoint function directly"""
    print("=" * 80)
    print("👥 Testing /people API Endpoint")
    print("=" * 80)
    print()
    
    # Use the same user_id as other test scripts
    user_id = "user-001"
    
    # Call the endpoint function directly
    print(f"📡 Calling get_people() function...")
    print(f"   Parameters: user_id={user_id}")
    print()
    
    response = await get_people(user_id=user_id)
    
    print()
    
    # Check if it's a JSONResponse (error) or dict (success)
    if hasattr(response, 'status_code'):
        print(f"❌ Error Response: {response.status_code}")
        if hasattr(response, 'body'):
            try:
                body = json.loads(response.body.decode())
                print(json.dumps(body, indent=2))
            except:
                print(response.body)
        return False
    
    if isinstance(response, dict):
        people = response.get('people', [])
        
        print(f"✅ Success! Found {len(people)} people")
        print()
        print("=" * 80)
        print("📋 PEOPLE RESULTS")
        print("=" * 80)
        print()
        
        if not people:
            print("⚠️  No people found. This might mean:")
            print("   1. No data has been ingested yet")
            print("   2. No relationships have been created")
            print("   3. Try running: python scripts/create_mock_data.py")
            print()
            return True
        
        # Show first 10 people
        for i, person in enumerate(people[:10], 1):
            print(f"👤 Person #{i}: {person.get('name', 'Unknown')}")
            print(f"   ID: {person.get('person_id', 'N/A')}")
            print(f"   Last Interaction: {person.get('last_interaction', 'Never')}")
            print(f"   Relationship Strength: {person.get('relationship_strength', 0.0):.3f}")
            tags = person.get('tags', [])
            if tags:
                print(f"   Tags: {', '.join(tags[:5])}{'...' if len(tags) > 5 else ''}")
            else:
                print(f"   Tags: (none)")
            print()
        
        if len(people) > 10:
            print(f"... and {len(people) - 10} more people")
            print()
        
        # Summary statistics
        print("=" * 80)
        print("📊 SUMMARY STATISTICS")
        print("=" * 80)
        print(f"Total People: {len(people)}")
        
        # Count people with/without interactions
        with_interactions = sum(1 for p in people if p.get('last_interaction'))
        without_interactions = len(people) - with_interactions
        print(f"  - With interactions: {with_interactions}")
        print(f"  - Without interactions: {without_interactions}")
        
        # Average relationship strength
        strengths = [p.get('relationship_strength', 0.0) for p in people if p.get('relationship_strength', 0.0) > 0]
        if strengths:
            avg_strength = sum(strengths) / len(strengths)
            print(f"  - Avg relationship strength: {avg_strength:.3f}")
            print(f"  - Max relationship strength: {max(strengths):.3f}")
            print(f"  - Min relationship strength: {min(strengths):.3f}")
        
        # Tag statistics
        all_tags = []
        for person in people:
            all_tags.extend(person.get('tags', []))
        unique_tags = set(all_tags)
        if unique_tags:
            print(f"  - Unique tags: {len(unique_tags)}")
            print(f"  - Most common tags: {', '.join(sorted(unique_tags)[:10])}")
        
        return True
    else:
        print(f"❌ Unexpected response type: {type(response)}")
        print(response)
        return False


if __name__ == "__main__":
    success = asyncio.run(test_people_endpoint())
    if not success:
        sys.exit(1)

