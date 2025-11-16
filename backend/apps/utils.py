import json
from datetime import datetime

def save_log(camera_id, detections):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "camera_id": camera_id,
        "detections": detections
    }

    with open("logs/detections.json", "a") as f:
        f.write(json.dumps(log_entry) + "\n")  # newline = JSONL format
