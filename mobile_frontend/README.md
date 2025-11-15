# Dandy Frontend - Locket-Style Mobile App

A beautiful, Locket-inspired frontend for the Relationship Quest Agent.

## Features

- 📸 **Photo Capture**: Take photos or upload from gallery
- ✍️ **Text Memories**: Quick text input for memories
- 🎯 **Quests View**: See AI-generated relationship quests
- 👥 **People View**: Browse your relationship network
- 📱 **Mobile-First**: Designed to look and feel like a native mobile app
- 🌙 **Dark Theme**: Beautiful black/dark design matching Locket

## Setup

### Option 1: Simple HTTP Server (Recommended for Hackathon)

```bash
# From the frontend directory
cd frontend

# Python 3
python3 -m http.server 3000

# Or Python 2
python -m SimpleHTTPServer 3000

# Or Node.js (if you have it)
npx serve .
```

Then open: `http://localhost:3000` on your phone (make sure your phone is on the same network)

### Option 2: Serve from FastAPI (Advanced)

You can also serve the frontend from FastAPI by adding static file serving to `main.py`.

## Configuration

Update the API URL in `app.js`:

```javascript
const API_BASE_URL = 'http://YOUR_IP:8000';  // Change to your backend IP
```

**Important**: Replace `localhost` with your computer's IP address when accessing from your phone:
- Mac: `ifconfig | grep "inet "` (look for your local IP, usually 192.168.x.x)
- Windows: `ipconfig` (look for IPv4 Address)
- Linux: `hostname -I`

## Usage

1. **Start Backend**: 
   ```bash
   uvicorn main:app --reload --host 0.0.0.0
   ```

2. **Start Frontend Server** (from frontend directory):
   ```bash
   python3 -m http.server 3000
   ```

3. **Open on Phone**:
   - Find your computer's IP address
   - Open `http://YOUR_IP:3000` in your phone's browser
   - Add to home screen for app-like experience

## Features

- **Circular Photo Grid**: Just like Locket
- **Camera Button**: Large, prominent camera button at bottom
- **Text Input**: Quick text memory creation
- **Quests**: View AI-generated relationship quests
- **People**: Browse your relationship network
- **Real-time Updates**: Automatically refreshes after creating memories

## Mobile Access

To access from your phone:

1. Make sure your phone and computer are on the same WiFi network
2. Find your computer's local IP (see Configuration above)
3. Open `http://YOUR_IP:3000` in your phone's browser
4. For best experience, add to home screen:
   - iOS: Safari → Share → Add to Home Screen
   - Android: Chrome → Menu → Add to Home Screen

## Troubleshooting

- **CORS Errors**: Make sure CORS is enabled in `main.py` (already added)
- **Can't Connect**: Check firewall settings, make sure port 8000 and 3000 are accessible
- **API Not Found**: Update `API_BASE_URL` in `app.js` to match your backend IP

