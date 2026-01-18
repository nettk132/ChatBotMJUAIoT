#!/bin/bash
# ========================================
# CSMJU Robot - Linux/RPi Startup Script
# ========================================

echo ""
echo "========================================"
echo "  CSMJU Robot - Starting..."
echo "========================================"
echo ""

# Set working directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# Check if virtual environment exists
if [ -f "venv/bin/activate" ]; then
    echo "[1/4] Activating virtual environment..."
    source venv/bin/activate
else
    echo "[WARNING] Virtual environment not found. Using system Python."
fi

# Run health check first
echo ""
echo "[2/4] Running health check..."
python3 scripts/health_check.py
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Health check failed. Please fix issues above."
    exit 1
fi

# Start Ollama if using local mode
echo ""
echo "[3/4] Starting Ollama (if local)..."
LLM_PROVIDER=$(python3 -c "import config; print(getattr(config, 'LLM_PROVIDER', 'ollama'))" 2>/dev/null)
if [ "$LLM_PROVIDER" = "ollama" ]; then
    # Check if Ollama is running
    if ! pgrep -x "ollama" > /dev/null; then
        ollama serve &
        sleep 2
    fi
fi

echo ""
echo "[4/4] Starting CSMJU Robot..."
echo ""
echo "========================================"
echo "  Press 'q' to quit, 'r' to reset"
echo "========================================"
echo ""

python3 main.py

echo ""
echo "Robot stopped."
