#!/bin/bash
# Day 1 Setup Script - Project Cleanup and Environment Setup

set -e  # Exit on error

echo "🚀 SENTINEL MVP - Day 1 Setup"
echo "=============================="
echo ""

# Step 1: Cleanup
echo "📦 Step 1: Cleaning up old files..."
rm -rf venv/ 2>/dev/null || true
rm -f performance_benchmark.py test_llm_crash.py test_firewall.py 2>/dev/null || true
rm -f server.log server_final.log 2>/dev/null || true
rmdir fine_tuned_weights/ warning_data_sets/ 2>/dev/null || true
echo "✅ Cleanup complete"
echo ""

# Step 2: Create virtual environment
echo "🐍 Step 2: Creating virtual environment..."
python3 -m venv venv
echo "✅ Virtual environment created"
echo ""

# Step 3: Activate and install dependencies
echo "📦 Step 3: Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Step 4: Create .env from template
echo "⚙️  Step 4: Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file (please update SECRET_KEY)"
else
    echo "ℹ️  .env already exists, skipping"
fi
echo ""

# Step 5: Create necessary directories
echo "📁 Step 5: Creating directories..."
mkdir -p data/logs
mkdir -p models
mkdir -p tests
echo "✅ Directories created"
echo ""

# Step 6: Verify installation
echo "🧪 Step 6: Verifying installation..."
python -c "import fastapi; print(f'✅ FastAPI {fastapi.__version__}')"
python -c "from llama_cpp import Llama; print('✅ llama-cpp-python installed')"
python -c "import passlib; print('✅ passlib installed')"
echo ""

echo "=============================="
echo "✅ Day 1 Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Download model: cd models && wget https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf"
echo "2. Test model: python scripts/test_model.py"
echo "3. Update .env file with your SECRET_KEY"
echo ""
