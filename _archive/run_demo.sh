#!/bin/bash
# Sentinel MVP - One-Click University Demo Launcher

# 1. Clean up existing processes
echo "🧹 Cleaning up old sessions..."
fuser -k 8000/tcp > /dev/null 2>&1
sleep 1

# 2. Activate Environment
echo "🐍 Activating Virtual Environment..."
source venv/bin/activate

# 3. Security Check
echo "🛡️ Verifying Security Models..."
if [ ! -f "models/Phi-3.5-mini-instruct-Q4_K_M.gguf" ]; then
    echo "⚠️ Warning: AI Model not found. Tier 2 AI might be inactive."
fi

# 4. Launch Sentinel
export PYTHONPATH=$PYTHONPATH:.
echo "🚀 Sentinel is launching at http://localhost:8000/dashboard"
echo "--- PRESS CTRL+C TO STOP SERVER ---"
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --log-level info
