#!/bin/bash
set -e

echo "🚀 Starting Ollama container..."
docker compose up -d

echo "⏳ Waiting for Ollama to be ready..."
until curl -s http://localhost:11434/api/tags > /dev/null 2>&1; do
    sleep 2
    echo "   Still waiting..."
done

echo "📦 Pulling tinyllama model (this may take a few minutes on first run)..."
docker exec ollama-json-parser ollama pull tinyllama

echo "✅ Setup complete! Ollama is running with tinyllama model."
echo "   You can now run: python main.py"
