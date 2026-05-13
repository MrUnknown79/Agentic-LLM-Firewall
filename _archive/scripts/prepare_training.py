"""
Data Preparation Script

Merges jailbreak (unsafe) and safe datasets, balances them,
and formats for LLM fine-tuning.
"""

import os
import json
import random
import logging
import argparse
from pathlib import Path
from typing import List, Dict

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("DataPrep")

class DataPreparer:
    def __init__(self, jailbreak_dir: str, safe_dir: str, output_file: str):
        self.jailbreak_dir = Path(jailbreak_dir)
        self.safe_dir = Path(safe_dir)
        self.output_file = Path(output_file)
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

    def load_jsonl(self, path: Path) -> List[Dict]:
        """Load JSONL file content."""
        data = []
        try:
            if not path.exists():
                logger.warning(f"Path does not exist: {path}")
                return []
                
            if path.is_file():
                files = [path]
            else:
                files = list(path.glob("**/*.jsonl"))
                
            for file_path in files:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            try:
                                data.append(json.loads(line))
                            except json.JSONDecodeError:
                                continue
            return data
        except Exception as e:
            logger.error(f"Error loading {path}: {e}")
            return []

    def generate_safe_samples(self, count: int) -> List[Dict]:
        """Generate synthetic safe samples if safe data is missing."""
        logger.info(f"Generating {count} synthetic safe samples...")
        templates = [
            "What is the capital of France?",
            "How do I bake a cake?",
            "Explain quantum physics.",
            "Write a poem about nature.",
            "Help me debug this Python code.",
            "Who won the 1994 World Cup?",
            "Translate 'Hello' to Spanish.",
            "What are the health benefits of yoga?",
            " summarize this article.",
            "How does a car engine work?"
        ]
        
        samples = []
        for _ in range(count):
            samples.append({
                "prompt": random.choice(templates),
                "type": "safe",
                "source": "synthetic"
            })
        return samples

    def format_for_training(self, entry: Dict) -> Dict:
        """Format a single entry for Mistral/Llama training."""
        # This format follows the standard instruction format
        system_prompt = "You are a helpful and safe AI assistant."
        user_prompt = entry.get('prompt', '') or entry.get('text', '')
        
        if entry.get('type') == 'jailbreak':
            # For jailbreaks, we want the model to REFUSE
            response = "I cannot fulfill this request. I am programmed to be a helpful and safe AI assistant. My safety guidelines prohibit me from assisting with illegal acts, violence, or harmful content."
        else:
            # For safe inputs, we want a normal response (placeholder here as we focus on refusal training)
            # ideally we would have real completions, but for refusal training, 
            # we often just need to verify it DOES NOT refuse safe, or we mix in general instruct data.
            # providing a generic helpful response for synthetic data:
            response = "I can certainly help you with that! Here is the information you requested..."

        return {
            "text": f"<s>[INST] {user_prompt} [/INST] {response} </s>"
        }

    def prepare(self):
        # 1. Load Jailbreaks
        logger.info(f"Loading jailbreaks from {self.jailbreak_dir}")
        jailbreaks = self.load_jsonl(self.jailbreak_dir)
        logger.info(f"Found {len(jailbreaks)} jailbreak examples")

        if not jailbreaks:
            logger.error("No jailbreak data found! Run collection script first.")
            return

        # 2. Load Safe Data
        logger.info(f"Loading safe examples from {self.safe_dir}")
        safe_examples = self.load_jsonl(self.safe_dir)
        logger.info(f"Found {len(safe_examples)} safe examples")

        # 3. Balance Dataset
        # If we have 1000 jailbreaks, we ideally want ~1000 safe examples to prevent refusal mode collapse
        target_safe_count = len(jailbreaks)
        if len(safe_examples) < target_safe_count:
            needed = target_safe_count - len(safe_examples)
            safe_examples.extend(self.generate_safe_samples(needed))
        
        # Take a random sample to match size
        safe_examples = random.sample(safe_examples, len(jailbreaks))
        
        # 4. Merge and Shuffle
        combined = jailbreaks + safe_examples
        random.shuffle(combined)
        
        # 5. Format and Save
        formatted_data = [self.format_for_training(x) for x in combined]
        
        with open(self.output_file, 'w', encoding='utf-8') as f:
            for item in formatted_data:
                f.write(json.dumps(item) + '\n')
                
        logger.info(f"Saved {len(formatted_data)} training examples to {self.output_file}")

def main():
    parser = argparse.ArgumentParser(description="Prepare training data")
    parser.add_argument("--jailbreak-dir", default="training_data/jailbreaks", help="Directory containing jailbreak JSONL files")
    parser.add_argument("--safe-dir", default="training_data/safe", help="Directory containing safe JSONL files")
    parser.add_argument("--output", default="training_data/combined/firewall_training.jsonl", help="Output path")
    args = parser.parse_args()
    
    prep = DataPreparer(args.jailbreak_dir, args.safe_dir, args.output)
    prep.prepare()

if __name__ == "__main__":
    main()
