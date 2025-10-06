#!/bin/bash

# Personal AI Chatbot - Production Startup Script
# This script starts the chatbot with production-optimized settings

echo "🤖 Starting Personal AI Chatbot..."
echo "📅 $(date)"
echo "🔧 Production Mode"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "📝 Please copy .env.example to .env and configure your API keys"
    exit 1
fi

# Check if requirements are installed
echo "📦 Checking dependencies..."
python -c "import streamlit, langchain, langgraph" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Dependencies not found. Installing..."
    pip install -r requirements.txt
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Set production environment variables
export STREAMLIT_SERVER_PORT=${PORT:-8501}
export STREAMLIT_SERVER_ADDRESS=${HOST:-0.0.0.0}
export STREAMLIT_SERVER_HEADLESS=true
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Log startup
echo "🚀 Starting Streamlit on ${STREAMLIT_SERVER_ADDRESS}:${STREAMLIT_SERVER_PORT}"
echo "📝 Logs will be saved to logs/app.log"

# Start the application with logging
streamlit run app.py \
    --server.port=${STREAMLIT_SERVER_PORT} \
    --server.address=${STREAMLIT_SERVER_ADDRESS} \
    --server.headless=true \
    --browser.gatherUsageStats=false \
    --theme.base=dark \
    --theme.primaryColor="#667eea" \
    --theme.backgroundColor="#0e1117" \
    --theme.secondaryBackgroundColor="#262730" \
    --theme.textColor="#fafafa" \
    2>&1 | tee logs/app.log

echo "👻 Chatbot stopped at $(date)"