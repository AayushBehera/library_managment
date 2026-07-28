#!/usr/bin/env bash
set -euo pipefail

echo "=== Search Engine Setup ==="

# Create storage directories
mkdir -p storage/raw storage/processed storage/indexes storage/embeddings

# Check for required tools
check_tool() {
  if ! command -v "$1" &> /dev/null; then
    echo "ERROR: $1 is not installed"
    exit 1
  fi
  echo "OK: $1 found"
}

echo ""
echo "--- Checking dependencies ---"
check_tool node
check_tool npm
check_tool java
check_tool python3
check_tool cargo
check_tool docker
check_tool protoc

# Frontend setup
echo ""
echo "--- Setting up frontend ---"
cd frontend && npm install && cd ..

# Python setup
echo ""
echo "--- Setting up AI pipeline ---"
cd ai-pipeline
python3 -m venv .venv 2>/dev/null || true
source .venv/bin/activate 2>/dev/null || true
pip install -r requirements.txt
cd ..

# Rust setup
echo ""
echo "--- Building core engine ---"
cd core-engine && cargo build --release && cd ..

echo ""
echo "=== Setup complete ==="
echo "Run 'docker-compose up' to start all services"
