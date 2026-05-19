#!/bin/bash
# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

set -e

echo "🧠 Pulling Ollama models for ClauseForge..."

models=("mistral" "qwen2.5" "phi3:mini")

for model in "${models[@]}"; do
    echo "📥 Pulling $model..."
    ollama pull "$model"
done

echo "✅ All models pulled successfully."
