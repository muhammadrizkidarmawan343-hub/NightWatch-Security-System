
from flask import Flask, render_template, request, redirect, url_for
from pathlib import Path
from datetime import datetime, timezone
import json

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EVENT_FILE = DATA_DIR / "events.json"

DATA_DIR.mkdir(exist_ok=True)

ALLOWED_EVENTS = {
    "SYSTEM_START": "System Started",
    "MOTION_DETECTED": "Motion Detected",
    "SECURITY_TEST": "Security Test",
    "NETWORK_EVENT": "Network Event"
}


def load_events():
    if not EVENT_FILE.exists():
        return []

    try:
        with EVENT_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_event(event_type, description):
    events = load_events()

    event = {
        "type": event_type,
        "description": description,
        "time": datetime.now(timezone.utc).isoformat()
    }

    events.insert(0, event)

    with EVENT_FILE.open("w", encoding="utf-8") as file:
        json.dump(events[:100], file, indent=4)

    return event


@app.route("/")
def dashboard():
    events = load_events()
    return render_template(
        "index.html",
        events=events,
        total=len(events)
    )


@app.route("/event", methods=["POST"])
def add_event():
    event_type = request.form.get("event_type", "")
    description = request.form.get("description", "").strip()

    if event_type not in ALLOWED_EVENTS:
        return "Invalid event type", 400

    if not description or len(description) > 150:
        return "Description must contain 1-150 characters", 400

    save_event(event_type, description)

    return redirect(url_for("dashboard"))


@app.route("/health")
def health():
    return {"status": "online", "project": "NightWatch"}


if __name__ == "__main__":
    save_event("SYSTEM_START", "NightWatch started")
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

