"""
Firewall Model Deployment Script

Handles safe updates of the firewall's LLM model with backup and rollback capabilities.
"""

import os
import shutil
import logging
import argparse
import datetime
import subprocess 
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("Deployer")

class FirewallDeployer:
    def __init__(self, target_dir: str):
        self.target_dir = Path(target_dir)
        self.target_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir = self.target_dir.parent / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def validate_model(self, source_dir: Path) -> bool:
        """Simple validation to ensure model files exist."""
        # Typically looking for adapter_model.safetensors/bin and config.json
        required_files = ["adapter_config.json"]
        has_weights = (source_dir / "adapter_model.safetensors").exists() or \
                      (source_dir / "adapter_model.bin").exists()
        
        if not has_weights:
            logger.error(f"No weights found in {source_dir}")
            return False
            
        for f in required_files:
            if not (source_dir / f).exists():
                logger.error(f"Missing required file: {f}")
                return False
        
        logger.info(f"Model at {source_dir} appears valid")
        return True

    def create_backup(self):
        """Backup current model files."""
        if not any(self.target_dir.iterdir()):
            logger.info("Target directory empty, skipping backup")
            return

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_dir / f"weights_{timestamp}"
        
        try:
            shutil.copytree(self.target_dir, backup_path)
            logger.info(f"Backup created at {backup_path}")
            
            # Rotate backups (keep last 5)
            backups = sorted(list(self.backup_dir.iterdir()))
            if len(backups) > 5:
                for old in backups[:-5]:
                    shutil.rmtree(old)
                    logger.info(f"Removed old backup: {old}")
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            raise

    def deploy(self, source_dir: str, restart: bool = False):
        """Deploy new model from source directory."""
        source = Path(source_dir)
        if not self.validate_model(source):
            logger.error("Validation failed, aborting deployment")
            return

        logger.info("Starting deployment...")
        try:
            self.create_backup()
            
            # Clear target and copy new files
            for item in self.target_dir.iterdir():
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
            
            for item in source.iterdir():
                if item.is_file():
                    shutil.copy2(item, self.target_dir)
                elif item.is_dir():
                    shutil.copytree(item, self.target_dir / item.name)
            
            logger.info("Files copied successfully")
            
            if restart:
                self.restart_server()
                
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            logger.info("Attempting automatic rollback...")
            self.rollback()

    def rollback(self, specific_version: str = None):
        """Rollback to previous version."""
        backups = sorted(list(self.backup_dir.iterdir()))
        if not backups:
            logger.error("No backups available")
            return

        target_backup = backups[-1]
        
        logger.info(f"Rolling back to {target_backup}")
        try:
            # Clear target
            for item in self.target_dir.iterdir():
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
                    
            # Restore backup
            for item in target_backup.iterdir():
                if item.is_file():
                    shutil.copy2(item, self.target_dir)
                elif item.is_dir():
                    shutil.copytree(item, self.target_dir / item.name)
            
            logger.info("Rollback successful")
            
        except Exception as e:
            logger.error(f"Critical error during rollback: {e}")

    def restart_server(self):
        """Restart the main application server."""
        # This is highly dependent on how the server is run (systemd, docker, or simple python process)
        # Assuming simple pkill/python restart for this environment
        logger.info("Restarting server...")
        try:
            subprocess.run(["pkill", "-f", "python main.py"], check=False)
            # We don't start it here because it might block; usually managed by a supervisor
            logger.info("Server stopped. Please restart it manually or rely on supervisor.")
        except Exception as e:
            logger.error(f"Failed to restart server: {e}")

def main():
    parser = argparse.ArgumentParser(description="Deploy firewall model updates")
    parser.add_argument("--source", help="Source directory containing new model")
    parser.add_argument("--target", default="fine_tuned_weights", help="Target directory")
    parser.add_argument("--backup", action="store_true", help="Force backup before deploy")
    parser.add_argument("--restart", action="store_true", help="Restart server after deploy")
    parser.add_argument("--rollback", action="store_true", help="Rollback to last backup")
    
    args = parser.parse_args()
    deployer = FirewallDeployer(args.target)
    
    if args.rollback:
        deployer.rollback()
    elif args.source:
        deployer.deploy(args.source, args.restart)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
