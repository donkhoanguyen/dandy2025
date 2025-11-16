"""
Test the /quests API endpoint directly
"""

import sys
import json
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import the endpoint function directly
from main import get_quests


async def test_api_endpoint():
    """Test the /quests endpoint function directly"""
    print("=" * 80)
    print("🌐 Testing /quests API Endpoint")
    print("=" * 80)
    print()
    
    # Call the endpoint function directly
    print("📡 Calling get_quests() function...")
    print("   Parameters: user_id=user-001, horizon_days=14, limit=5")
    print()
    
    response = await get_quests(
        user_id="user-001",
        horizon_days=14,
        limit=5  # Limit to 5 to save API calls
    )
    
    print()
    
    # Check if it's a JSONResponse (error) or dict (success)
    if hasattr(response, 'status_code'):
        print(f"❌ Error Response: {response.status_code}")
        print(response.body if hasattr(response, 'body') else response)
        return False
    
    if isinstance(response, dict):
        data = response
        
        print(f"✅ Success! Generated {len(data.get('quests', []))} quests")
        print()
        print("=" * 80)
        print("📋 QUEST RESULTS")
        print("=" * 80)
        print()
        
        for i, quest in enumerate(data.get('quests', [])[:3], 1):  # Show first 3
            print(f"🎯 Quest #{i}: {quest.get('person', {}).get('name', 'Unknown')}")
            print(f"   Type: {quest.get('quest_type')}")
            print(f"   Priority: {quest.get('priority', 0):.1f}")
            print(f"   Title: {quest.get('quest_title', 'N/A')}")
            print(f"   Explanation: {quest.get('quest_explanation', 'N/A')}")
            print()
            print(f"   💬 Suggested Message:")
            print(f"   {quest.get('suggested_message', 'N/A')}")
            print()
            print(f"   📝 Reason: {quest.get('reason', 'N/A')[:100]}...")
            print()
            print("-" * 80)
            print()
        
        # Summary
        print("=" * 80)
        print("📊 SUMMARY")
        print("=" * 80)
        print(f"User ID: {data.get('user_id')}")
        print(f"Generated At: {data.get('generated_at')}")
        print(f"Horizon Days: {data.get('horizon_days')}")
        print(f"Total Quests: {len(data.get('quests', []))}")
        
        # Quest type breakdown
        quest_types = {}
        for quest in data.get('quests', []):
            qtype = quest.get('quest_type', 'UNKNOWN')
            quest_types[qtype] = quest_types.get(qtype, 0) + 1
        
        print(f"\nQuest Types:")
        for qtype, count in sorted(quest_types.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {qtype}: {count}")
        
        return True
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return False


if __name__ == "__main__":
    success = asyncio.run(test_api_endpoint())
    if not success:
        sys.exit(1)

