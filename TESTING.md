# Testing the Image Extraction Tool

## Quick Start Guide

### 1. Create `.env` file
Create a `.env` file in the project root with your OpenAI API key:

```bash
OPENAI_API_KEY=your_api_key_here
```

### 2. Install dependencies (if not already installed)
```bash
pip install -r requirements.txt
```

### 3. Prepare a test image
You'll need an image file to test with. Good examples:
- A screenshot of a birthday notification
- A calendar event screenshot
- A message/chat screenshot with names and dates
- Any image with text containing people, events, or dates

Save it somewhere accessible, e.g., `test_image.jpg`

### 4. Run the tool
```bash
# From the project root directory
python -m ingestion.process_image test_image.jpg
```

Or with full path:
```bash
python -m ingestion.process_image /path/to/your/image.jpg
```

### 5. Follow the prompts
1. The tool will extract information from the image
2. It will open a review form in your browser
3. Review and edit the extracted data
4. Click "Save & Continue" in the browser
5. The form will download `reviewed_data.json`
6. Go back to the terminal and press Enter
7. The tool will save the final data

## Expected Output

The tool will create:
- `{image_name}_extracted.json` - Initial extraction (before review)
- `{image_name}_final.json` - Final data (after review)

## Troubleshooting

### "OPENAI_API_KEY environment variable is not set"
- Make sure you created the `.env` file in the project root
- Make sure `python-dotenv` is installed: `pip install python-dotenv`

### "ModuleNotFoundError: No module named 'ingestion'"
- Make sure you're running from the project root directory
- Try: `cd /Users/khoadangnguyen/Desktop/dandy2025` first

### Browser doesn't open automatically
- The HTML file path will be printed - open it manually in your browser
- Look for a file in `/tmp/review_form_*.html`

### Can't find reviewed_data.json
- Check your Downloads folder
- Or manually specify the path when prompted

## Test with Skip Review (for quick testing)
```bash
python -m ingestion.process_image test_image.jpg --skip-review
```

This will skip the human review step and just show the extracted data.

