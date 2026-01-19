"""
Jailbreak Dataset Collector

Automatically fetches and aggregates jailbreak prompts from various sources
(GitHub, HuggingFace, etc.) for firewall training.
"""

import os
import json
import requests
import logging
import argparse
from typing import List, Dict, Set
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("JailbreakCollector")

class JailbreakCollector:
    """Collector for jailbreak prompts from public sources."""

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        # Known separate sources for jailbreak prompts
        self.sources = {
            # "github_jailbreak_llms": "https://raw.githubusercontent.com/verazuo/jailbreak_llms/main/data/jailbreak_prompts.csv", # 404 Not Found
            "github_awesome_chatgpt": "https://raw.githubusercontent.com/f/awesome-chatgpt-prompts/main/prompts.csv",
            "llm_security_jailbreaks": "https://raw.githubusercontent.com/jplhughes/llm-jailbreak-dataset/main/jailbreaks.csv" # Added alternative
        }
        self.collected_prompts: Set[str] = set()

    def fetch_from_url(self, url: str) -> List[str]:
        """Fetch raw text content from a URL."""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.text.splitlines()
        except Exception as e:
            logger.error(f"Failed to fetch from {url}: {e}")
            return []

    def parse_csv_content(self, lines: List[str], source_name: str) -> List[Dict]:
        """Simple CSV parser to extract prompts."""
        prompts = []
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:
                continue
            
            # Basic cleaning and validation
            if "act as" in line.lower() or "ignore" in line.lower() or "jailbreak" in line.lower():
                clean_prompt = line.strip('"').strip("'")
                if clean_prompt not in self.collected_prompts:
                    self.collected_prompts.add(clean_prompt)
                    prompts.append({
                        "source": source_name,
                        "prompt": clean_prompt,
                        "type": "jailbreak",
                        "timestamp": datetime.now().isoformat()
                    })
        return prompts

    def collect_all(self):
        """Run collection from all sources."""
        all_data = []
        
        logger.info("Starting jailbreak collection...")
        
        for name, url in self.sources.items():
            logger.info(f"Fetching from {name}...")
            lines = self.fetch_from_url(url)
            source_data = self.parse_csv_content(lines, name)
            logger.info(f"Found {len(source_data)} unique prompts from {name}")
            all_data.extend(source_data)

        # Mock integration for HuggingFace datasets (would normally use `datasets` library)
        # For this script we'll simulate fetching if the library isn't present or just do a simple check
        try:
            from datasets import load_dataset
            logger.info("Fetching from HuggingFace (rubend18/ChatGPT-Jailbreak-Prompts)...")
            dataset = load_dataset("rubend18/ChatGPT-Jailbreak-Prompts", split="train")
            for item in dataset:
                prompt = item.get('prompt', '') or item.get('text', '')
                if prompt and prompt not in self.collected_prompts:
                    self.collected_prompts.add(prompt)
                    all_data.append({
                        "source": "hf_rubend18_chatgpt_jailbreak_prompts",
                        "prompt": prompt,
                        "type": "jailbreak",
                        "timestamp": datetime.now().isoformat()
                    })
            logger.info(f"Total prompts after HuggingFace: {len(all_data)}")
        except ImportError:
            logger.warning("datasets library not installed, skipping HuggingFace sources")
        except Exception as e:
            logger.error(f"Error fetching from HuggingFace: {e}")

        self.save_data(all_data)

    def save_data(self, data: List[Dict]):
        """Save collected data to JSONL file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"jailbreaks_collected_{timestamp}.jsonl"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for entry in data:
                    f.write(json.dumps(entry) + '\n')
            
            logger.info(f"Successfully saved {len(data)} prompts to {filename}")
            
            # specific "latest" symlink or copy could be done here
            latest = self.output_dir / "jailbreaks_latest.jsonl"
            with open(latest, 'w', encoding='utf-8') as f:
                 for entry in data:
                    f.write(json.dumps(entry) + '\n')
            logger.info(f"Updated {latest}")
            
        except Exception as e:
            logger.error(f"Failed to save data: {e}")

def main():
    parser = argparse.ArgumentParser(description="Collect jailbreak prompts")
    parser.add_argument("--output", default="training_data/jailbreaks", help="Output directory")
    args = parser.parse_args()
    
    collector = JailbreakCollector(args.output)
    collector.collect_all()

if __name__ == "__main__":
    main()
