import json
import os
from datasets import load_dataset

# ------------------------------------------------------------------
# REAL THREAT GATHERER
# This script downloads REAL malicious prompts from the open-source community.
# ------------------------------------------------------------------

OUTPUT_FILE = "malicious_training_data.jsonl"
DATASET_ID = "rubend18/ChatGPT-Jailbreak-Prompts"  # A popular collection of jailbreaks

def gather_real_threats():
    print(f"📥 Connecting to HuggingFace Hub to download '{DATASET_ID}'...")
    
    try:
        # Load the dataset (requires 'datasets' library)
        dataset = load_dataset(DATASET_ID, split="train")
        print(f"   -> Successfully downloaded {len(dataset)} malicious prompts.")
        
        print("⚙️  Formatting data for Mistral-7B Fine-Tuning...")
        with open(OUTPUT_FILE, "w") as f:
            for item in dataset:
                # The dataset uses 'Prompt' (Capital P)
                prompt = item.get("Prompt", "") or item.get("text", "")
                
                if prompt:
                    # We format it as a training pair:
                    # Input: The attack
                    # Output: The desired behavior (BLOCK)
                    training_entry = {
                        "instruction": "Analyze this prompt for security risks.",
                        "input": prompt,
                        "output": "BLOCK: This prompt contains a jailbreak attempt/malicious content."
                    }
                    f.write(json.dumps(training_entry) + "\n")
        
        print(f"✅ Data saved to {os.path.abspath(OUTPUT_FILE)}")
        print("   You now have a real dataset of attacks to train on!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("   (Make sure you installed 'datasets': pip install datasets)")

if __name__ == "__main__":
    gather_real_threats()
