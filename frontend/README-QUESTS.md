# Quest Frontend

A modern, mobile-first frontend for the Quest Generation Pipeline.

## Features

✅ **Core Features**
- Display quest list with titles, persons, types, and priorities
- Show detailed quest information in modal
- Copy suggested messages to clipboard
- Visual priority indicators (high/medium/low)
- Quest type badges with color coding
- Loading states and error handling
- Mobile-responsive design

✅ **Nice to Have**
- Filter by quest type
- Sort by priority or name
- Pull-to-refresh (on mobile)
- Adjustable horizon days and limit
- Relationship strength indicators
- Event and task displays

## Quest Types & Colors

- **CHECK_IN_EVENT** - Amber/Orange (upcoming events)
- **FULFILL_TASK** - Blue (open tasks)
- **RECONNECT_WEAK_TIE** - Purple (weak relationships)
- **CARE_CHECK_IN** - Green (friends/family)
- **MENTOR_UPDATE** - Teal (mentor relationships)
- **OPPORTUNITY_REACH_OUT** - Yellow (professional)
- **GENERIC_SOCIAL_PING** - Gray (default)

## Priority Levels

- **High** (≥5.0) - Red
- **Medium** (3.0-4.9) - Yellow
- **Low** (<3.0) - Gray

## Quick Start

### Prerequisites

1. Backend must be running on `http://localhost:8000`
2. Python 3 installed

### Running the Frontend

**Option 1: Using the shell script**
```bash
cd frontend
./serve-quests.sh
```

**Option 2: Using Python directly**
```bash
cd frontend
python3 -m http.server 3002
```

**Option 3: Using any HTTP server**
```bash
cd frontend
# Using Node.js http-server
npx http-server -p 3002

# Using PHP
php -S localhost:3002
```

### Access the App

Open your browser and navigate to:
```
http://localhost:3002/quests.html
```

## API Configuration

The frontend is configured to connect to:
- **API Base URL**: `http://localhost:8000`
- **Default User ID**: `user-001`
- **Default Horizon Days**: 14
- **Default Limit**: 7

To change these, edit `quest-app.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000';
const DEFAULT_USER_ID = 'user-001';
const DEFAULT_HORIZON_DAYS = 14;
const DEFAULT_LIMIT = 7;
```

## Usage

1. **View Quests**: Quests load automatically on page load
2. **Filter**: Use the "Filter by Type" dropdown to show specific quest types
3. **Sort**: Use the "Sort by" dropdown to change ordering
4. **Adjust Settings**: Change horizon days and limit, then click "Apply"
5. **View Details**: Click "View Details" on any quest card
6. **Copy Message**: Click "Copy Message" to copy the suggested message to clipboard
7. **Refresh**: Click the refresh button or use Cmd/Ctrl+R

## Keyboard Shortcuts

- `Cmd/Ctrl + R` - Refresh quests
- `Escape` - Close modal

## File Structure

```
frontend/
├── quests.html          # Main HTML file
├── quest-style.css      # Stylesheet
├── quest-app.js         # Application logic
├── serve-quests.sh      # Server script
└── README-QUESTS.md     # This file
```

## Testing Checklist

- [x] Fetches quests successfully
- [x] Displays all quest info
- [x] Handles empty list
- [x] Handles API errors
- [x] Copy message works
- [x] Detail modal works
- [x] Mobile responsive
- [x] Loading states
- [x] Priority indicators
- [x] Type badges color-coded
- [x] Filtering works
- [x] Sorting works
- [x] Pull-to-refresh works

## Troubleshooting

**Quests not loading?**
- Check if backend is running on port 8000
- Check browser console for errors
- Verify CORS is enabled on backend

**Styling looks broken?**
- Ensure `quest-style.css` is in the same directory
- Check browser console for CSS loading errors

**Copy to clipboard not working?**
- Ensure you're using HTTPS or localhost (clipboard API requirement)
- Check browser permissions

## Design Notes

- Dark theme optimized for mobile viewing
- Card-based layout with clear visual hierarchy
- Smooth animations and transitions
- Accessible color contrasts
- Touch-friendly button sizes

