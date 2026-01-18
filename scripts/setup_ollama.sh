#!/bin/bash
# ===========================================
# CSMJU Robot - Ollama Docker Setup Script
# ===========================================

echo "=========================================="
echo "  CSMJU Robot - Setting up Ollama Docker"
echo "=========================================="

# Start Ollama container
echo "[1/3] Starting Ollama container..."
docker-compose up -d ollama

# Wait for Ollama to be ready
echo "[2/3] Waiting for Ollama to start..."
sleep 5

# Check if Ollama is running
until curl -s http://localhost:11434/api/tags > /dev/null 2>&1; do
    echo "Waiting for Ollama..."
    sleep 2
done

echo "[3/3] Pulling LLM model (this may take a while)..."
# Pull the model
docker exec -it csmju-ollama ollama pull llama3.2

echo ""
echo "=========================================="
echo "  Ollama is ready!"
echo "  API: http://localhost:11434"
echo "=========================================="
