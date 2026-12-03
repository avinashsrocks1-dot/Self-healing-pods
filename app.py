from flask import Flask, jsonify, request
from datetime import datetime, timedelta, timezone
from threading import Lock

app = Flask(__name__)
_state_lock = Lock()
_hang_until = None

@app.get("/")
def home():
    return jsonify(service="self-healing-demo", status="running")

@app.get("/healthz")
def liveness():
    with _state_lock:
        hanging = _hang_until is not None and datetime.now(timezone.utc) < _hang_until
    if hanging:
        return jsonify(status="hung", message="simulated application hang"), 500
    return jsonify(status="ok"), 200

@app.get("/ready")
def readiness():
    with _state_lock:
        hanging = _hang_until is not None and datetime.now(timezone.utc) < _hang_until
    return (jsonify(ready=not hanging), 200 if not hanging else 503)

@app.post("/simulate-hang")
def simulate_hang():
    global _hang_until
    seconds = min(max(int(request.args.get("seconds", "420")), 10), 1800)
    with _state_lock:
        _hang_until = datetime.now(timezone.utc) + timedelta(seconds=seconds)
    return jsonify(message="hang simulated", seconds=seconds), 202

@app.get("/status")
def status():
    with _state_lock:
        hanging = _hang_until is not None and datetime.now(timezone.utc) < _hang_until
    return jsonify(hanging=hanging, time=datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, threaded=True)
