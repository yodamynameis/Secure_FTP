import json
import datetime

LOG_FILE = "data/logs.json"

def log_event(event):
    entry = {
        "timestamp": str(datetime.datetime.now()),
        "event": event
    }

    try:
        with open(LOG_FILE, "r") as f:
            logs = json.load(f)
    except:
        logs = []

    logs.append(entry)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)