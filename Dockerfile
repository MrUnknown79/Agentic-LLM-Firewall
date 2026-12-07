# AEGIS Agentic LLM Firewall — Production Container
FROM python:3.12-slim

WORKDIR /app

# Install system build dependencies for llama.cpp & C++ bindings
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir --upgrade llama-cpp-python

# Copy application files
COPY . .

# Expose API & Dashboard port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Start server
CMD ["python", "main.py"]
