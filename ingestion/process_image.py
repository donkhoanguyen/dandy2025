"""
Main Image Processing Script
Entry point for processing images and extracting structured information
"""

import sys
import os
import json
import argparse
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingestion.agents.ingestion_agent import IngestionAgent
from ingestion.form_generator import generate_form_data, form_data_to_entities
from ingestion.review_interface import open_review_form, load_reviewed_data


def process_image(
    image_path: str,
    output_dir: Optional[str] = None,
    skip_review: bool = False
) -> dict:
    """
    Process an image: extract entities, generate form, allow review, return final data
    
    Args:
        image_path: Path to image file
        output_dir: Directory to save output files (default: same as image)
        skip_review: If True, skip the review step and return extracted data directly
        
    Returns:
        Dict with final extracted entities
    """
    # Validate image path
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    print(f"📸 Processing image: {image_path}")
    
    # Read image
    with open(image_path, 'rb') as f:
        image_bytes = f.read()
    
    # Initialize agent
    agent = IngestionAgent()
    
    # Extract text/context from image
    print("🔍 Extracting text and context from image...")
    try:
        extracted_text = agent.extract_text_from_image(image_bytes)
        print(f"✅ Extracted text ({len(extracted_text)} characters)")
    except Exception as e:
        raise Exception(f"Failed to extract text from image: {str(e)}")
    
    # Extract entities
    print("🤖 Extracting structured entities...")
    try:
        extracted_entities = agent.process(extracted_text)
        
        if "error" in extracted_entities:
            print(f"⚠️  Warning: {extracted_entities['error']}")
        
        # Count extracted items
        people_count = len(extracted_entities.get("people", []))
        events_count = len(extracted_entities.get("events", []))
        tasks_count = len(extracted_entities.get("tasks", []))
        interests_count = len(extracted_entities.get("interests", []))
        topics_count = len(extracted_entities.get("topics", []))
        
        print(f"✅ Extracted: {people_count} people, {events_count} events, {tasks_count} tasks, {interests_count} interests, {topics_count} topics")
    except Exception as e:
        raise Exception(f"Failed to extract entities: {str(e)}")
    
    # Generate form data
    print("📋 Generating form structure...")
    form_data = generate_form_data(extracted_entities)
    print(f"✅ Generated form with {len(form_data['fields'])} fields")
    
    # Save initial extraction
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(image_path))
    
    os.makedirs(output_dir, exist_ok=True)
    
    base_name = Path(image_path).stem
    initial_output_path = os.path.join(output_dir, f"{base_name}_extracted.json")
    with open(initial_output_path, 'w', encoding='utf-8') as f:
        json.dump(extracted_entities, f, indent=2, ensure_ascii=False)
    print(f"💾 Saved initial extraction to: {initial_output_path}")
    
    # Human review step
    if not skip_review:
        print("\n" + "="*60)
        print("👤 Human Review Step")
        print("="*60)
        print("Opening review form in your browser...")
        print("Please review and edit the extracted information.")
        print("After saving, the form will download a JSON file named 'reviewed_data.json'")
        print("="*60)
        
        try:
            html_path = open_review_form(form_data)
            print(f"📄 Review form opened: {html_path}")
            
            # Wait for user to review
            print("\n📝 Instructions:")
            print("   1. Review and edit the form in your browser")
            print("   2. Click 'Save & Continue' button")
            print("   3. The form will download 'reviewed_data.json' to your Downloads folder")
            print("   4. Come back here and press Enter")
            
            input("\n⏸️  Press Enter after you've reviewed and saved the form...")
            
            # Try to find reviewed data in common locations
            reviewed_json_paths = [
                os.path.join(output_dir, "reviewed_data.json"),
                os.path.join(os.path.expanduser("~/Downloads"), "reviewed_data.json"),
                os.path.join(os.path.expanduser("~/Desktop"), "reviewed_data.json"),
            ]
            
            reviewed_form_data = None
            found_path = None
            
            for path in reviewed_json_paths:
                if os.path.exists(path):
                    reviewed_form_data = load_reviewed_data(path)
                    if reviewed_form_data:
                        found_path = path
                        break
            
            if reviewed_form_data and found_path:
                print(f"✅ Loaded reviewed data from: {found_path}")
                # Convert form data back to entities
                final_entities = form_data_to_entities(reviewed_form_data)
            else:
                print("⚠️  Could not find reviewed_data.json")
                print("   Searched in:")
                for path in reviewed_json_paths:
                    print(f"     - {path}")
                print("\n   You can manually specify the path, or we'll use the initial extraction.")
                
                manual_path = input("   Enter path to reviewed_data.json (or press Enter to skip): ").strip()
                if manual_path and os.path.exists(manual_path):
                    reviewed_form_data = load_reviewed_data(manual_path)
                    if reviewed_form_data:
                        print("✅ Loaded reviewed data")
                        final_entities = form_data_to_entities(reviewed_form_data)
                    else:
                        print("⚠️  Could not load reviewed data, using initial extraction")
                        final_entities = extracted_entities
                else:
                    print("⚠️  Using initial extraction")
                    final_entities = extracted_entities
                    
        except KeyboardInterrupt:
            print("\n⚠️  Review cancelled, using initial extraction")
            final_entities = extracted_entities
        except Exception as e:
            print(f"⚠️  Error during review: {e}")
            print("   Using initial extraction")
            final_entities = extracted_entities
    else:
        print("⏭️  Skipping review step")
        final_entities = extracted_entities
    
    # Save final output
    final_output_path = os.path.join(output_dir, f"{base_name}_final.json")
    with open(final_output_path, 'w', encoding='utf-8') as f:
        json.dump(final_entities, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Saved final data to: {final_output_path}")
    
    return final_entities


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description="Extract structured information from images (birthdays, events, etc.)"
    )
    parser.add_argument(
        "image_path",
        type=str,
        help="Path to image file"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output directory for JSON files (default: same as image)"
    )
    parser.add_argument(
        "--skip-review",
        action="store_true",
        help="Skip the human review step"
    )
    
    args = parser.parse_args()
    
    try:
        result = process_image(
            image_path=args.image_path,
            output_dir=args.output,
            skip_review=args.skip_review
        )
        
        print("\n" + "="*60)
        print("✅ Processing complete!")
        print("="*60)
        print(f"People: {len(result.get('people', []))}")
        print(f"Events: {len(result.get('events', []))}")
        print(f"Tasks: {len(result.get('tasks', []))}")
        print(f"Interests: {len(result.get('interests', []))}")
        print(f"Topics: {len(result.get('topics', []))}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

