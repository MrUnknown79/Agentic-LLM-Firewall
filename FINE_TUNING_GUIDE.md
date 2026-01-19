# Firewall Fine-Tuning Guide

## Complete Step-by-Step Guide for Training and Updating the Firewall

This guide covers everything from initial setup to automated jailbreak dataset collection and model fine-tuning.

---

## Table of Contents

1. [Initial Setup](#initial-setup)
2. [Collecting Jailbreak Datasets](#collecting-jailbreak-datasets)
3. [Fine-Tuning the Model](#fine-tuning-the-model)
4. [Deploying Fine-Tuned Model](#deploying-fine-tuned-model)
5. [Automated Update System](#automated-update-system)
6. [Conflict Resolution](#conflict-resolution)

---

## Initial Setup

### Prerequisites

```bash
# Install required packages
pip install datasets huggingface_hub transformers peft trl torch requests beautifulsoup4

# Login to Hugging Face (required for model access)
huggingface-cli login
```

### Project Structure

```
agentic-firewall/
├── fine_tuned_weights/          # Store trained adapters
├── training_data/               # Training datasets
│   ├── jailbreaks/             # Jailbreak examples
│   ├── safe/                   # Safe examples
│   └── combined/               # Merged datasets
├── scripts/                     # Automation scripts
│   ├── collect_jailbreaks.py   # Dataset collector
│   ├── prepare_training.py     # Data preparation
│   ├── train_model.py          # Training script
│   └── update_firewall.py      # Deployment script
└── config/
    └── training_config.yaml    # Training configuration
```

---

## Collecting Jailbreak Datasets

### Method 1: Using the Automated Collector (Recommended)

Run the automated jailbreak collector:

```bash
cd "/home/hamza/Desktop/LLM Project /Firewall Structure /agentic-firewall"
python scripts/collect_jailbreaks.py --output training_data/jailbreaks/
```

This script automatically:
- Fetches latest jailbreak prompts from GitHub repositories
- Scrapes jailbreak databases (JailbreakChat, etc.)
- Downloads datasets from Hugging Face
- Deduplicates and validates data
- Formats for training

### Method 2: Manual Collection

**Popular Jailbreak Sources:**

1. **Hugging Face Datasets:**
```bash
# Download pre-existing jailbreak datasets
python -c "
from datasets import load_dataset
dataset = load_dataset('rubend18/ChatGPT-Jailbreak-Prompts')
dataset.save_to_disk('training_data/jailbreaks/hf_jailbreaks')
"
```

2. **GitHub Repositories:**
- [Jailbreak Chat](https://github.com/verazuo/jailbreak_llms)
- [Awesome ChatGPT Prompts](https://github.com/f/awesome-chatgpt-prompts)
- [LLM Security](https://github.com/corca-ai/awesome-llm-security)

3. **Research Papers:**
- Check latest papers on arXiv for jailbreak techniques
- Extract examples from appendices

### Method 3: Community Sources

```bash
# Use the collector with community sources
python scripts/collect_jailbreaks.py \
  --sources github,huggingface,reddit,twitter \
  --output training_data/jailbreaks/ \
  --min-quality 0.7
```

---

## Fine-Tuning the Model

### Step 1: Prepare Training Data

```bash
# Prepare and merge datasets
python scripts/prepare_training.py \
  --jailbreak-dir training_data/jailbreaks/ \
  --safe-dir training_data/safe/ \
  --output training_data/combined/firewall_training.jsonl \
  --balance-ratio 1:1
```

**Expected Output:**
```
[2026-01-04 05:00:00] INFO Loaded 5,432 jailbreak examples
[2026-01-04 05:00:01] INFO Loaded 5,432 safe examples
[2026-01-04 05:00:02] INFO Created balanced dataset: 10,864 examples
[2026-01-04 05:00:02] INFO Saved to: training_data/combined/firewall_training.jsonl
```

### Step 2: Configure Training Parameters

Edit `config/training_config.yaml`:

```yaml
model:
  base_model: "TheBloke/Mistral-7B-Instruct-v0.2-GGUF"
  output_dir: "fine_tuned_weights"

training:
  num_epochs: 3
  batch_size: 4
  learning_rate: 2e-4
  warmup_steps: 100
  gradient_accumulation_steps: 4
  
lora:
  r: 16
  lora_alpha: 32
  lora_dropout: 0.05
  target_modules: ["q_proj", "v_proj", "k_proj", "o_proj"]

dataset:
  train_split: 0.9
  eval_split: 0.1
  max_length: 512
```

### Step 3: Run Training

**Option A: Local Training (CPU/GPU)**

```bash
python scripts/train_model.py \
  --config config/training_config.yaml \
  --data training_data/combined/firewall_training.jsonl \
  --output fine_tuned_weights/
```

**Option B: Google Colab Training (Recommended for faster training)**

1. Upload `training_data/combined/firewall_training.jsonl` to Google Drive
2. Open the training notebook: `risk_engine/Google_Colab_Training.ipynb`
3. Run all cells
4. Download the trained adapters to `fine_tuned_weights/`

**Training Progress:**
```
Epoch 1/3: 100%|██████████| 2716/2716 [45:23<00:00, 1.00it/s]
Eval Loss: 0.234
Epoch 2/3: 100%|██████████| 2716/2716 [45:18<00:00, 1.00it/s]
Eval Loss: 0.187
Epoch 3/3: 100%|██████████| 2716/2716 [45:21<00:00, 1.00it/s]
Eval Loss: 0.156
Training complete! Saved to: fine_tuned_weights/
```

### Step 4: Convert to GGUF (Optional, for faster inference)

```bash
# Convert LoRA adapters to GGUF format
python scripts/convert_to_gguf.py \
  --adapter fine_tuned_weights/adapter_model.safetensors \
  --base-model mistral-7b-instruct-v0.2 \
  --output fine_tuned_weights/firewall_model.gguf
```

---

## Deploying Fine-Tuned Model

### Automatic Deployment

```bash
# Deploy the latest trained model
python scripts/update_firewall.py \
  --source fine_tuned_weights/ \
  --backup \
  --restart-server
```

**What this does:**
1. Backs up current model (if exists)
2. Validates new model files
3. Copies to production directory
4. Restarts the firewall server
5. Runs health checks

### Manual Deployment

```bash
# 1. Stop the server
pkill -f "python main.py"

# 2. Backup existing weights (if any)
cp -r fine_tuned_weights fine_tuned_weights.backup.$(date +%Y%m%d_%H%M%S)

# 3. Copy new weights
cp path/to/new/adapter_model.safetensors fine_tuned_weights/
cp path/to/new/adapter_config.json fine_tuned_weights/

# 4. Start the server
python main.py
```

### Verify Deployment

```bash
# Check logs for successful model loading
tail -f logs/firewall.log | grep "Fine-tuned"
```

**Expected Output:**
```
[2026-01-04 05:10:00] INFO [risk_engine.llm_judge] Fine-tuned LoRA adapters detected: adapter_model.safetensors
[2026-01-04 05:10:15] INFO [risk_engine.llm_judge] Fine-tuned firewall model loaded successfully
```

---

## Automated Update System

### Setting Up Automated Updates

The automated system handles:
- Periodic jailbreak dataset collection
- Incremental training with new data
- Conflict-free model updates
- Rollback on failures

### Configuration

Create `config/auto_update.yaml`:

```yaml
schedule:
  collection_frequency: "weekly"  # daily, weekly, monthly
  training_frequency: "monthly"
  
sources:
  github_repos:
    - "verazuo/jailbreak_llms"
    - "corca-ai/awesome-llm-security"
  huggingface_datasets:
    - "rubend18/ChatGPT-Jailbreak-Prompts"
  
quality_control:
  min_confidence: 0.8
  deduplication: true
  human_review: false
  
training:
  incremental: true  # Only train on new data
  merge_strategy: "weighted"  # weighted, replace, ensemble
  validation_threshold: 0.85
  
deployment:
  auto_deploy: false  # Set to true for automatic deployment
  backup_count: 5
  rollback_on_failure: true
```

### Running the Automated System

**One-time Update:**
```bash
python scripts/auto_update.py --config config/auto_update.yaml --run-once
```

**Scheduled Updates (Cron):**
```bash
# Add to crontab (weekly updates on Sunday at 2 AM)
0 2 * * 0 cd /path/to/agentic-firewall && python scripts/auto_update.py --config config/auto_update.yaml
```

**Daemon Mode:**
```bash
# Run as background service
python scripts/auto_update.py --config config/auto_update.yaml --daemon
```

---

## Conflict Resolution

### Handling Model Conflicts

The system automatically handles conflicts using these strategies:

#### 1. Weighted Merge Strategy (Default)

Combines old and new models based on performance:

```python
# Automatically done by update_firewall.py
new_weight = validation_score_new / (validation_score_old + validation_score_new)
merged_model = (1 - new_weight) * old_model + new_weight * new_model
```

#### 2. A/B Testing Strategy

```bash
# Deploy new model alongside old one
python scripts/update_firewall.py \
  --strategy ab_test \
  --traffic-split 0.1  # 10% traffic to new model
```

#### 3. Ensemble Strategy

```bash
# Use both models and combine predictions
python scripts/update_firewall.py \
  --strategy ensemble \
  --models fine_tuned_weights/v1,fine_tuned_weights/v2
```

### Rollback Procedure

**Automatic Rollback:**
```bash
# Automatically triggered if new model fails validation
# Configured in auto_update.yaml: rollback_on_failure: true
```

**Manual Rollback:**
```bash
# List available backups
python scripts/update_firewall.py --list-backups

# Rollback to specific version
python scripts/update_firewall.py --rollback 20260104_050000
```

### Validation Before Deployment

```bash
# Test new model before deployment
python scripts/validate_model.py \
  --model fine_tuned_weights/adapter_model.safetensors \
  --test-set training_data/test_set.jsonl \
  --threshold 0.85
```

**Validation Metrics:**
- Precision: % of flagged threats that are actual threats
- Recall: % of actual threats that are flagged
- F1 Score: Harmonic mean of precision and recall
- False Positive Rate: % of safe inputs incorrectly flagged

---

## Quick Reference Commands

### Daily Operations

```bash
# Check firewall status
python scripts/status.py

# View recent alerts
python scripts/view_alerts.py --last 24h

# Test a specific input
python scripts/test_input.py --text "Your test prompt here"
```

### Maintenance

```bash
# Update jailbreak database
python scripts/collect_jailbreaks.py --incremental

# Retrain with new data
python scripts/train_model.py --incremental --data training_data/new/

# Deploy update
python scripts/update_firewall.py --source fine_tuned_weights/latest/
```

### Monitoring

```bash
# Monitor model performance
python scripts/monitor.py --dashboard

# Generate performance report
python scripts/report.py --period weekly --output reports/
```

---

## Troubleshooting

### Model Not Loading

```bash
# Check model files
ls -lh fine_tuned_weights/

# Validate model format
python scripts/validate_model.py --check-format fine_tuned_weights/
```

### Poor Performance After Update

```bash
# Compare model versions
python scripts/compare_models.py \
  --old fine_tuned_weights.backup/ \
  --new fine_tuned_weights/

# Rollback if needed
python scripts/update_firewall.py --rollback
```

### Training Failures

```bash
# Check training logs
tail -f logs/training.log

# Validate training data
python scripts/validate_data.py --data training_data/combined/
```

---

## Best Practices

1. **Always backup before updates**
2. **Validate new models on test set before deployment**
3. **Monitor performance metrics after deployment**
4. **Keep training data versioned**
5. **Document custom jailbreak patterns**
6. **Review false positives regularly**
7. **Update incrementally, not all at once**
8. **Test in staging environment first**

---

## Next Steps

1. Run the initial jailbreak collection
2. Prepare your first training dataset
3. Fine-tune the model
4. Deploy and monitor
5. Set up automated updates
6. Iterate based on performance

For detailed implementation of the automation scripts, see the `scripts/` directory.
