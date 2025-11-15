# Dandy2025 - Relationship Quest Agent

A personal relationship assistant that extracts information from images and text, stores it in a knowledge graph, and generates social "quests" to help you maintain relationships.

## Features

### 🖼️ Image Processing with Human Review
Extract structured information from images (birthday notifications, event screenshots, etc.) with a human-in-the-loop review process.

```bash
python -m ingestion.process_image path/to/image.jpg
```

**What it does:**
1. Extracts text and context from images using OpenAI Vision API
2. Extracts structured entities (people, events, tasks, interests)
3. Opens a review form in your browser for editing
4. Saves final structured data as JSON

### 📊 Knowledge Graph Storage
Store relationships, events, tasks, and interactions in a structured format.

### 🎯 Quest Generation
Generate personalized quests to help you maintain relationships.

## Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "OPENAI_API_KEY=your_key_here" > .env
```

### 2. Process an Image

```bash
# Basic usage
python -m ingestion.process_image screenshot.jpg

# Skip review step (for testing)
python -m ingestion.process_image screenshot.jpg --skip-review

# Custom output directory
python -m ingestion.process_image screenshot.jpg -o ./output
```

### 3. Output

The tool creates:
- `{image_name}_extracted.json` - Initial extraction (before review)
- `{image_name}_final.json` - Final data (after review)

## Project Structure

```
dandy2025/
├── ingestion/          # Image/text ingestion pipeline
│   ├── agents/         # Ingestion and Memory agents
│   ├── process_image.py # Main image processing script
│   ├── form_generator.py # Form structure generator
│   └── review_interface.py # HTML form for human review
├── quests/            # Quest generation pipeline
├── shared/            # Shared utilities (LLM client, prompts)
├── docs/              # Detailed documentation
└── main.py            # FastAPI backend (optional)
```

## Documentation

See [docs/README.md](docs/README.md) for complete documentation including:
- System architecture
- Agent pipeline
- Data model and ontology
- API design

## Requirements

- Python 3.12+
- OpenAI API key
- See [requirements.txt](requirements.txt) for dependencies

## Development

See [TESTING.md](TESTING.md) for testing instructions.

## License

MIT

