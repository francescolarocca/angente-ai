#!/usr/bin/env bash
# Setup Ollama for LLM post-processing
set -e

echo "🦙 Setting up Ollama for overlay-mic..."

# Check if Ollama is already installed
if command -v ollama &> /dev/null; then
    echo "✅ Ollama already installed"
else
    echo "📦 Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
fi

# Start Ollama service (if not running)
if ! pgrep -x "ollama" > /dev/null; then
    echo "🔌 Starting Ollama service..."
    ollama serve &
    sleep 3
fi

# Pull the default model
MODEL="llama3.1:8b"
echo "📥 Pulling model: $MODEL (~4.7GB, this may take a while)..."
ollama pull $MODEL

echo ""
echo "🎉 Ollama setup complete!"
echo ""
echo "✅ Model ready: $MODEL"
echo "💡 Test formatting with: python scripts/test_formatter.py"
echo "💡 Change mode in config: ~/.config/overlay-mic/config.json"
