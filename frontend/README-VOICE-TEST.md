# Voice Recording Test Page

Simple test page to test voice recording and transcription with the backend.

## How to Use

1. **Start your backend:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0
   ```

2. **Open the test page:**
   - Option 1: Open `test-voice.html` directly in your browser (double-click)
   - Option 2: Serve it with a simple HTTP server:
     ```bash
     cd frontend
     python3 -m http.server 3001
     ```
     Then open: `http://localhost:3001/test-voice.html`

3. **Test recording:**
   - Click "Start Recording"
   - Allow microphone access when prompted
   - Speak your message (e.g., "Had coffee with Sarah today, she mentioned her exam next week")
   - Click "Stop Recording"
   - The audio will be sent to the backend, transcribed with Whisper, and processed

## Features

- ✅ Browser-based audio recording (no file upload needed)
- ✅ Real-time recording status
- ✅ Audio preview before sending
- ✅ Configurable API URL and User ID
- ✅ Error handling and status messages

## Supported Audio Formats

The recorder uses WebM format (widely supported by browsers). The backend accepts:
- `.webm` (from browser recording)
- `.mp3`
- `.m4a`
- `.wav`
- And other formats supported by Whisper API

## Troubleshooting

- **"Browser does not support audio recording"**: Use Chrome, Firefox, or Edge
- **Microphone not working**: Check browser permissions
- **Backend connection error**: Make sure backend is running on the configured URL
- **CORS errors**: Make sure CORS is enabled in `main.py` (already added)

