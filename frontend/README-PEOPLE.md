# People Frontend

A clean, modern frontend for viewing and managing your relationship network.

## Features

- **People List**: View all people in your network with their relationship information
- **Relationship Strength**: Visual bar showing relationship strength (computed from interactions)
- **Last Interaction**: See when you last interacted with each person
- **Tags**: View labels and tags associated with each person
- **Filtering**: Filter people by tags
- **Sorting**: Sort by name, relationship strength, or last interaction date
- **Stats**: View summary statistics (total people, average strength, etc.)

## Quick Start

### 1. Start the Backend

Make sure the FastAPI backend is running:

```bash
cd /path/to/dandy2025
uvicorn main:app --reload
```

The backend should be available at `http://localhost:8000`

### 2. Start the Frontend Server

```bash
cd frontend
./serve-people.sh
```

Or manually:

```bash
cd frontend
python3 -m http.server 3003
```

### 3. Open in Browser

Navigate to: `http://localhost:3003/people.html`

## Usage

### Viewing People

- The page automatically loads people for the default user (`user-001`)
- Each person card shows:
  - **Avatar**: Initials in a circle
  - **Name**: Person's display name
  - **Person ID**: Unique identifier
  - **Relationship Strength**: Visual bar and numeric value
  - **Last Interaction**: Relative time (e.g., "2 days ago")
  - **Tags**: Labels and interests

### Filtering

- **Tag Filter**: Select a tag from the dropdown to show only people with that tag
- Select "All Tags" to show everyone

### Sorting

Sort options:
- **Name (A → Z)**: Alphabetical by name
- **Name (Z → A)**: Reverse alphabetical
- **Relationship Strength (High → Low)**: Strongest relationships first
- **Relationship Strength (Low → High)**: Weakest relationships first
- **Last Interaction (Recent → Old)**: Most recent interactions first
- **Last Interaction (Old → Recent)**: Oldest interactions first

### Changing User ID

1. Enter a different user ID in the "User ID" field
2. Click "Apply"
3. The page will reload with data for that user

### Stats Bar

The stats bar at the top shows:
- **Total People**: Number of people currently displayed (after filtering)
- **Avg Strength**: Average relationship strength
- **With Interactions**: Number of people who have at least one interaction

## API Endpoint

The frontend calls:

```
GET /people?user_id={user_id}
```

Response format:

```json
{
  "people": [
    {
      "person_id": "person-123",
      "name": "Alice",
      "last_interaction": "2025-11-15T10:00:00Z",
      "relationship_strength": 6.5,
      "tags": ["friend", "colleague"]
    }
  ]
}
```

## Files

- `people.html` - Main HTML structure
- `people-style.css` - Styling (matches quest frontend design system)
- `people-app.js` - JavaScript for API calls, filtering, and rendering
- `serve-people.sh` - Script to start the development server

## Design

The frontend uses the same design system as the quests frontend:
- Clean, minimal aesthetic
- Dark mode support (follows system preference)
- Responsive design (mobile-friendly)
- Consistent typography and spacing

## Troubleshooting

### "Failed to load people"

- Check that the backend is running on `http://localhost:8000`
- Verify the user ID exists in the database
- Check browser console for detailed error messages

### No people showing

- Make sure you've ingested some data first
- Try running: `python scripts/create_mock_data.py`
- Check that the user ID is correct

### CORS errors

- Make sure CORS is enabled in the backend (it should be by default)
- Check that you're accessing the frontend from the correct port

