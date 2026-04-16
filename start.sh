#!/bin/bash
echo "============================================"
echo "   IntelliReview - AI Code Review Tool"
echo "============================================"

# Check for API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo ""
  echo "⚠️  ANTHROPIC_API_KEY is not set!"
  echo "   Export it before running:"
  echo "   export ANTHROPIC_API_KEY=your_key_here"
  echo ""
  read -p "Enter your Anthropic API key now (or press Enter to skip): " key
  if [ -n "$key" ]; then
    export ANTHROPIC_API_KEY="$key"
  else
    echo "No key provided. The AI review feature will not work."
  fi
fi

echo ""
echo "Installing dependencies..."
pip install -r requirements.txt -q

echo ""
echo "Starting IntelliReview on http://localhost:8000"
echo "Press Ctrl+C to stop."
echo ""
uvicorn app:app --reload --host 0.0.0.0 --port 8000
