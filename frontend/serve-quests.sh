#!/bin/bash
# Simple HTTP server for Quest Frontend
# Serves on port 3002

cd "$(dirname "$0")"
echo "🚀 Starting Quest Frontend server on http://localhost:3002"
echo "📁 Serving from: $(pwd)"
echo ""
echo "Make sure the backend is running on http://localhost:8000"
echo ""
python3 -m http.server 3002

