#!/bin/bash
# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

set -e

echo "🔨 Setting up ClauseForge development environment..."

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Created virtual environment"
fi

# Activate venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -e .[dev]
echo "✅ Installed dependencies"

# Setup pre-commit
pre-commit install
echo "✅ Setup pre-commit hooks"

# Copy .env.example if .env doesn't exist
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env from .env.example"
fi

echo "🚀 Setup complete! Run 'source venv/bin/activate' to begin."
