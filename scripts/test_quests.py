"""
Test script for quest generation endpoint
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from quests.agents.relationship_analyst import RelationshipAnalyst
from quests.agents.quest_generator import QuestGenerator
from quests.agents.message_coach import MessageCoach


def test_quest_generation(user_id: str = "user-001", horizon_days: int = 14, limit: int = 7):
    """Test the full quest generation pipeline"""
    print("=" * 80)
    print("🧪 Testing Quest Generation Pipeline")
    print("=" * 80)
    print(f"User ID: {user_id}")
    print(f"Horizon: {horizon_days} days")
    print(f"Limit: {limit} quests")
    print()
    
    try:
        # Step 1: RelationshipAnalyst
        print("🔍 Step 1: Finding quest candidates...")
        analyst = RelationshipAnalyst()
        analysis_result = analyst.process(user_id, horizon_days)
        candidates = analysis_result.get('quest_candidates', [])
        print(f"✅ Found {len(candidates)} candidates")
        
        if not candidates:
            print("⚠️  No candidates found. Make sure mock data is created.")
            return
        
        # Show sample candidates
        print(f"\n📋 Sample candidates (first 3):")
        for i, candidate in enumerate(candidates[:3], 1):
            print(f"   {i}. {candidate.get('name')} - {candidate.get('relationship_type')} "
                  f"(strength: {candidate.get('relationship_strength', 0):.2f})")
            reasons = candidate.get('reason', '').split(';')
            for reason in reasons[:2]:  # Show first 2 reasons
                print(f"      - {reason.strip()}")
        
        # Step 2: QuestGenerator
        print(f"\n📊 Step 2: Ranking and selecting top {limit} quests...")
        generator = QuestGenerator()
        ranked_quests = generator.process(candidates, limit)
        print(f"✅ Selected {len(ranked_quests)} quests")
        
        if not ranked_quests:
            print("⚠️  No quests after ranking")
            return
        
        # Show ranked quests
        print(f"\n🏆 Ranked quests:")
        for i, quest in enumerate(ranked_quests, 1):
            print(f"\n   {i}. {quest.get('name')} (Priority: {quest.get('priority', 0):.1f})")
            print(f"      Type: {quest.get('quest_type')}")
            print(f"      Reason: {quest.get('reason', 'N/A')[:80]}...")
        
        # Step 3: MessageCoach (just show first 2 to save API calls)
        print(f"\n💬 Step 3: Generating personalized messages (first 2 only for demo)...")
        message_coach = MessageCoach(user_id=user_id)
        
        demo_quests = ranked_quests[:2]  # Just demo first 2
        final_quests = []
        
        for i, quest in enumerate(demo_quests, 1):
            print(f"\n   [{i}/{len(demo_quests)}] Generating message for {quest.get('name')}...")
            try:
                complete_quest = message_coach.process(quest, user_id)
                final_quests.append(complete_quest)
                
                print(f"      ✅ Generated:")
                print(f"         Title: {complete_quest.get('quest_title', 'N/A')}")
                print(f"         Explanation: {complete_quest.get('quest_explanation', 'N/A')[:80]}...")
                print(f"         Message: {complete_quest.get('suggested_message', 'N/A')[:100]}...")
            except Exception as e:
                print(f"      ⚠️  Error: {e}")
                final_quests.append({
                    **quest,
                    "quest_title": f"Reach out to {quest.get('name', 'them')}",
                    "quest_explanation": quest.get('reason', 'Time to reconnect'),
                    "suggested_message": f"Hey {quest.get('name', 'there')}! How have you been?"
                })
        
        # Summary
        print("\n" + "=" * 80)
        print("✅ Quest Generation Test Complete!")
        print("=" * 80)
        print(f"\nSummary:")
        print(f"  - Candidates found: {len(candidates)}")
        print(f"  - Quests ranked: {len(ranked_quests)}")
        print(f"  - Messages generated: {len(final_quests)}")
        print(f"\nTop quest types:")
        quest_types = {}
        for quest in ranked_quests:
            qtype = quest.get('quest_type', 'UNKNOWN')
            quest_types[qtype] = quest_types.get(qtype, 0) + 1
        for qtype, count in sorted(quest_types.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {qtype}: {count}")
        
        return {
            "candidates": len(candidates),
            "ranked_quests": len(ranked_quests),
            "generated_messages": len(final_quests),
            "quest_types": quest_types
        }
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    result = test_quest_generation()
    if result:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed!")
        sys.exit(1)

