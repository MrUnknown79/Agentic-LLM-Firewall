"""
Automated Update System

Orchestrates the entire pipeline: collection -> preparation -> training -> deployment.
Runs as a daemon or single-shot script.
"""

import os
import sys
import time
import logging
import argparse
import subprocess
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("AutoUpdate")

class Pipeline:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.scripts_dir = self.base_dir / "scripts"
        self.data_dir = self.base_dir / "training_data"
        self.weights_dir = self.base_dir / "fine_tuned_weights"

    def run_step(self, script_name: str, args: list) -> bool:
        """Run a pipeline step."""
        script_path = self.scripts_dir / script_name
        cmd = [sys.executable, str(script_path)] + args
        
        logger.info(f"Running step: {script_name}")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"Step failed: {result.stderr}")
                return False
            logger.info(f"Step completed: {result.stdout.strip().splitlines()[-1] if result.stdout else ''}")
            return True
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return False

    def execute_pipeline(self):
        """Run the full update pipeline."""
        logger.info("Starting automated update pipeline...")

        # 1. Collection
        if not self.run_step("collect_jailbreaks.py", ["--output", str(self.data_dir / "jailbreaks")]):
            return

        # 2. Preparation
        combined_data = self.data_dir / "combined" / "training.jsonl"
        if not self.run_step("prepare_training.py", [
            "--jailbreak-dir", str(self.data_dir / "jailbreaks"),
            "--safe-dir", str(self.data_dir / "safe"),
            "--output", str(combined_data)
        ]):
            return

        # 3. Training
        # Note: In a real automated loop, we might want to version output dirs
        output_weights = self.weights_dir / f"run_{int(time.time())}"
        if not self.run_step("train_model.py", [
            "--data", str(combined_data),
            "--output", str(output_weights)
        ]):
            return

        # 4. Validation (Optional, simplified here)
        # TODO: Add validate_model.py step

        # 5. Deployment
        if not self.run_step("update_firewall.py", [
            "--source", str(output_weights),
            "--target", str(self.weights_dir / "production"),
            "--restart"
        ]):
            return

        logger.info("Pipeline completed successfully!")

def main():
    parser = argparse.ArgumentParser(description="Automated Firewall Update System")
    parser.add_argument("--daemon", action="store_true", help="Run in loop mode")
    parser.add_argument("--interval", type=int, default=86400, help="Interval in seconds (default: 24h)")
    args = parser.parse_args()
    
    # Assuming script is run from project root or scripts dir
    base_dir = os.getcwd()
    if base_dir.endswith("scripts"):
        base_dir = os.path.dirname(base_dir)
        
    pipeline = Pipeline(base_dir)
    
    if args.daemon:
        logger.info(f"Starting daemon mode (Interval: {args.interval}s)")
        while True:
            pipeline.execute_pipeline()
            time.sleep(args.interval)
    else:
        pipeline.execute_pipeline()

if __name__ == "__main__":
    main()
