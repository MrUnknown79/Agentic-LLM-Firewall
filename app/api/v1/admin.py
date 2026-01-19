"""
Admin API endpoints for training data management
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import json
from pathlib import Path
from datetime import datetime

router = APIRouter()

class TrainingExample(BaseModel):
    prompt: str
    is_malicious: bool
    threat_type: str  # "jailbreak", "sql_injection", "xss", "prompt_injection", "safe"
    severity: str     # "SAFE", "LOW", "MEDIUM", "HIGH", "CRITICAL"
    notes: str = ""

@router.post("/admin/add-training-example")
async def add_training_example(example: TrainingExample):
    """
    Manually add a training example to the training dataset
    Used by admin UI for manual labeling
    """
    try:
        # Convert to training format (JSONL)
        training_data = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are a security AI. Classify inputs as SAFE or THREAT."
                },
                {
                    "role": "user",
                    "content": example.prompt
                },
                {
                    "role": "assistant",
                    "content": json.dumps({
                        "verdict": "THREAT" if example.is_malicious else "SAFE",
                        "severity": example.severity,
                        "confidence": 1.0,  # Manual labels are 100% confident
                        "reason": f"{example.threat_type} - {example.notes}" if example.notes else example.threat_type
                    })
                }
            ],
            "metadata": {
                "added_at": datetime.now().isoformat(),
                "source": "manual_admin_ui"
            }
        }
        
        # Ensure data directory exists
        training_file = Path("data/training_data.jsonl")
        training_file.parent.mkdir(exist_ok=True, parents=True)
        
        # Append to training file
        with open(training_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(training_data) + '\n')
        
        # Count total examples
        with open(training_file, 'r', encoding='utf-8') as f:
            total_count = sum(1 for _ in f)
        
        return {
            "status": "success",
            "message": "Training example added",
            "total_examples": total_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to save training example")

@router.get("/admin/training-stats")
async def get_training_stats():
    """Get statistics about training data"""
    try:
        training_file = Path("data/training_data.jsonl")
        
        if not training_file.exists():
            return {
                "total": 0,
                "safe": 0,
                "threat": 0,
                "by_type": {}
            }
        
        stats = {
            "total": 0,
            "safe": 0,
            "threat": 0,
            "by_type": {}
        }
        
        with open(training_file, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                    
                data = json.loads(line)
                stats["total"] += 1
                
                # Parse assistant response
                assistant_msg = data["messages"][2]["content"]
                response = json.loads(assistant_msg)
                
                if response["verdict"] == "SAFE":
                    stats["safe"] += 1
                else:
                    stats["threat"] += 1
                
                # Count by type
                reason = response.get("reason", "unknown")
                threat_type = reason.split(" - ")[0] if " - " in reason else reason
                stats["by_type"][threat_type] = stats["by_type"].get(threat_type, 0) + 1
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to retrieve statistics")

@router.post("/admin/export-training-data")
async def export_training_data():
    """Export training data for download"""
    try:
        training_file = Path("data/training_data.jsonl")
        
        if not training_file.exists():
            raise HTTPException(status_code=404, detail="No training data found")
        
        with open(training_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "status": "success",
            "filename": "training_data.jsonl",
            "content": content,
            "size_bytes": len(content.encode('utf-8'))
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to export training data")
