#!/bin/bash

echo "🚀 Starting HealthGuard AI Frontend..."
cd frontend

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ Virtual environment created and activated"
fi

# Install dependencies if needed
if [ ! -f "venv/bin/streamlit" ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the server
echo "🌟 Starting Streamlit app on http://localhost:8501"
streamlit run app.py
