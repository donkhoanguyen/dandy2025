#!/bin/bash
# Simple HTTP server for People Frontend
# Serves on port 3003

cd "$(dirname "$0")"
echo "🚀 Starting People Frontend server on http://localhost:3003"
echo "📁 Serving from: $(pwd)"
echo ""
echo "Make sure the backend is running on http://localhost:8000"
echo ""
python3 -m http.server 3003

