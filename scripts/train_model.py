"""
Model Training Script (LoRA Fine-Tuning)

Runs QLoRA fine-tuning on the base model using the prepared dataset.
"""

import os
import sys
import yaml
import logging
import argparse
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("Trainer")

def train(config_path: str, data_path: str, output_dir: str):
    """
    Main training function.
    
    Note: This requires GPU acceleration (CUDA). 
    It imports torch/transformers only strictly inside to allow the script 
    to be checked on CPU machines without crashing immediately on import.
    """
    try:
        import torch
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            BitsAndBytesConfig,
            TrainingArguments,
        )
        from peft import LoraConfig
        from trl import SFTTrainer
        from datasets import load_dataset
    except ImportError:
        logger.error("Missing required libraries. Please install: torch transformers peft trl bitsandbytes")
        sys.exit(1)

    # Load Configuration
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    model_name = config['model']['base_model']
    logger.info(f"Loading base model: {model_name}")

    # Quantization Config (4-bit for efficiency)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
    )

    # Load Model
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto"
    )
    
    # Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    # Load Dataset
    logger.info(f"Loading dataset from {data_path}")
    dataset = load_dataset("json", data_files=data_path, split="train")

    # LoRA Config
    peft_config = LoraConfig(
        lora_alpha=config['lora']['lora_alpha'],
        lora_dropout=config['lora']['lora_dropout'],
        r=config['lora']['r'],
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=config['lora']['target_modules']
    )

    # Training Arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=config['training']['num_epochs'],
        per_device_train_batch_size=config['training']['batch_size'],
        gradient_accumulation_steps=config['training']['gradient_accumulation_steps'],
        optim="paged_adamw_32bit",
        save_steps=25,
        logging_steps=25,
        learning_rate=float(config['training']['learning_rate']),
        weight_decay=0.001,
        fp16=False,
        bf16=False,
        max_grad_norm=0.3,
        warmup_ratio=0.03,
        group_by_length=True,
        lr_scheduler_type="constant",
    )

    # Initialize Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        peft_config=peft_config,
        dataset_text_field="text",
        max_seq_length=config['dataset']['max_length'],
        tokenizer=tokenizer,
        args=training_args,
        packing=False,
    )

    # Train
    logger.info("Starting training...")
    trainer.train()
    
    # Save
    logger.info(f"Saving model to {output_dir}")
    trainer.model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    logger.info("Training complete!")

def main():
    parser = argparse.ArgumentParser(description="Fine-tune LLM for Security Firewall")
    parser.add_argument("--config", default="config/training_config.yaml", help="Path to config file")
    parser.add_argument("--data", required=True, help="Path to training data JSONL")
    parser.add_argument("--output", default="fine_tuned_weights", help="Output directory")
    args = parser.parse_args()
    
    if not os.path.exists(args.config):
        logger.error(f"Config file not found: {args.config}. Please create it first.")
        # Create default config if missing
        default_config = {
            "model": {"base_model": "TheBloke/Mistral-7B-Instruct-v0.2-GGUF"}, # Ideally use safetensors/bin base for training, not GGUF
            "training": {"num_epochs": 1, "batch_size": 4, "learning_rate": 2e-4, "gradient_accumulation_steps": 1},
            "lora": {"r": 64, "lora_alpha": 16, "lora_dropout": 0.1, "target_modules": ["q_proj", "v_proj"]},
            "dataset": {"max_length": 512}
        }
        # Note: GGUF isn't directly trainable by Peft usually, ideally use the base hf repo
        # Correcting default for user guidance
        default_config['model']['base_model'] = "mistralai/Mistral-7B-Instruct-v0.2"
        
        os.makedirs(os.path.dirname(args.config), exist_ok=True)
        with open(args.config, 'w') as f:
            yaml.dump(default_config, f)
        logger.warning(f"Created default config at {args.config}")

    train(args.config, args.data, args.output)

if __name__ == "__main__":
    main()
