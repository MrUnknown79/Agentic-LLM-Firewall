# SENTINEL Firewall Models

## Phi-3.5 Mini Instruct (Tier 2 - Fast AI)

**Model**: Phi-3.5 Mini Instruct  
**Size**: 2.3GB (Q4_K_M quantization)  
**RAM Required**: ~3GB when loaded  
**Purpose**: Fast threat screening with AI

### Download Instructions

```bash
# Download from Hugging Face
wget https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf

# Verify file size (should be ~2.3GB)
ls -lh Phi-3.5-mini-instruct-Q4_K_M.gguf
```

### Alternative Download (if wget fails)

1. Go to: https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF
2. Click on "Files and versions"
3. Download: `Phi-3.5-mini-instruct-Q4_K_M.gguf`
4. Move to this directory

### Verify Model

```bash
# Test loading
cd ..
python scripts/test_model.py
```

---

## Model Specifications

| Property | Value |
|----------|-------|
| Parameters | 3.8B |
| Quantization | Q4_K_M |
| Context Window | 2048 tokens |
| File Size | ~2.3GB |
| RAM Usage | ~3GB |
| Inference Speed | <200ms (CPU) |

---

**Note**: Do not commit model files to git (they're in .gitignore)
