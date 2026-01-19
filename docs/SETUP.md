# Setup Guide

## Prerequisites

- **Python**: 3.9 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Disk Space**: 5GB (for model + dependencies)
- **OS**: Linux, macOS, or Windows with WSL

## Quick Setup (Automated)

```bash
cd "/home/hamza/Desktop/LLM Project /Firewall Structure/agentic-firewall"
chmod +x complete_setup.sh
./complete_setup.sh
```

This script automatically:
1. Cleans up old files
2. Creates virtual environment
3. Installs dependencies
4. Downloads AI model (2.3GB)
5. Runs tests

**Time**: ~10-15 minutes

## Manual Setup

### 1. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Download AI Model
```bash
cd models
wget https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf
cd ..
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env and set SECRET_KEY
nano .env
```

Generate SECRET_KEY:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Run Server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Verify Installation

### Test Model Loading
```bash
python scripts/test_model.py
```

### Run Tests
```bash
pytest tests/test_analyzer.py -v
```

### Check API
```bash
curl http://localhost:8000/
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000
# Kill it
kill -9 <PID>
```

### Model Download Fails
Download manually from: https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Permission Denied
```bash
chmod +x *.sh
```

## Docker Setup

### Build & Run
```bash
docker-compose up --build
```

### Access
- API: http://localhost:8000
- Docs: http://localhost:8000/api/docs

## Next Steps

1. Register a user: `POST /api/v1/register`
2. Login: `POST /api/v1/login`
3. Test analysis: `POST /api/v1/analyze`
4. View docs: http://localhost:8000/api/docs
