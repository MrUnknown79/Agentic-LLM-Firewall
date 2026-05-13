import sys
import os
import json
from datasets import load_dataset

def train_model():
    print("🚀 STARTING REAL FINE-TUNING JOB (QLoRA)")
    print("---------------------------------------")
    print("⚠️  CRITICAL REQUIREMENT: NVIDIA GPU with 12GB+ VRAM required.")
    
    # Check for GPU
    try:
        import torch
        if not torch.cuda.is_available():
            print("\n❌ FATAL: No NVIDIA GPU detected.")
            print("   Fine-tuning Mistral-7B on CPU is practically impossible (would take months).")
            print("   Please run this script on a machine with a GPU (e.g., RunPod, AWS, or local RTX card).")
            return
    except ImportError:
        print("\n❌ FATAL: 'torch' not installed. Please install PyTorch first.")
        return

    try:
        from unsloth import FastLanguageModel
        from trl import SFTTrainer
        from transformers import TrainingArguments
    except ImportError:
        print("\n❌ FATAL: 'unsloth' library not found.")
        print("   To run REAL training, you must install: `pip install \"unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git\"`")
        return

    confirm = input("\nAre you sure you want to proceed? This will download 10GB+ of models. (y/n): ")
    if confirm.lower() != 'y':
        print("Aborting.")
        return

    # 1. Load Model
    print("\n1. Loading Mistral-7B (4-bit)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name = "unsloth/mistral-7b-instruct-v0.2-bnb-4bit",
        max_seq_length = 2048,
        dtype = None,
        load_in_4bit = True,
    )

    # 2. Add LoRA Adapters
    print("\n2. Adding LoRA Adapters...")
    model = FastLanguageModel.get_peft_model(
        model,
        r = 16,
        target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha = 16,
        lora_dropout = 0,
        bias = "none",
        use_gradient_checkpointing = True, 
    )

    # 3. Load Data
    print("\n3. Loading malicious_training_data.jsonl...")
    dataset = load_dataset("json", data_files="malicious_training_data.jsonl", split="train")

    # 4. Train
    print("\n4. Starting Training (This may take hours)...")
    trainer = SFTTrainer(
        model = model,
        tokenizer = tokenizer,
        train_dataset = dataset,
        dataset_text_field = "text",
        max_seq_length = 2048,
        dataset_num_proc = 2,
        args = TrainingArguments(
            per_device_train_batch_size = 2,
            gradient_accumulation_steps = 4,
            warmup_steps = 5,
            max_steps = 60, # Small run for demo
            learning_rate = 2e-4,
            fp16 = not torch.cuda.is_bf16_supported(),
            bf16 = torch.cuda.is_bf16_supported(),
            logging_steps = 1,
            optim = "adamw_8bit",
            output_dir = "outputs",
        ),
    )

    trainer.train()
    
    print("\n✅ Training Complete!")
    model.save_pretrained("fine_tuned_mistral_firewall")
    print("   -> Model saved to ./fine_tuned_mistral_firewall")

if __name__ == "__main__":
    train_model()
