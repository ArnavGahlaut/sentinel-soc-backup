"""
Network Security Module — Standalone API (REAL LOGIC VERSION)
Owner: Arnav
Run: python app.py
Starts on http://localhost:5001

This replaces the earlier dummy-data version. It wires in:
  - traffic_monitor.py  -> real rule-based intrusion/port-scan detection
  - phishing_model.py   -> real ML-based phishing URL classifier

On startup, this simulates some background traffic so /detect-intrusion
has real alerts to show immediately during a demo. In the live/final
version, replace the simulated traffic with an actual sniff() call
(see traffic_monitor.py --live) running in a background thread.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from traffic_monitor import NetworkMonitor, simulate_traffic
from phishing_model import train_model, load_model, predict_url
import os

app = Flask(__name__)
# Allows the Sentinel AI SOC console (served on a different origin) to call
# these endpoints from the browser. Routes and response formats are unchanged.
CORS(app)

# ---- Set up the intrusion monitor with some demo traffic on startup ----
monitor = NetworkMonitor()
simulate_traffic(monitor)  # replace with real sniff() in production

# ---- Load the trained phishing model (or train it if not present yet) ----
MODEL_PATH = "phishing_model.joblib"
if os.path.exists(MODEL_PATH):
    phishing_clf = load_model()
else:
    phishing_clf = train_model(sample_frac=1.0)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "module": "network-security"})


@app.route('/detect-intrusion', methods=['GET'])
def detect_intrusion():
    alerts = monitor.get_alerts()
    return jsonify({
        "status": "success",
        "threat_detected": len(alerts) > 0,
        "alert_count": len(alerts),
        "alerts": alerts[-10:],  # most recent 10, so the response doesn't grow unbounded
        "severity": "critical" if any(a["severity"] == "critical" for a in alerts) else
                    ("high" if any(a["severity"] == "high" for a in alerts) else
                     ("medium" if alerts else "none")),
    })


@app.route('/scan-url', methods=['POST'])
def scan_url():
    data = request.get_json()
    url = data.get('url', '')
    if not url:
        return jsonify({"error": "Missing 'url' in request body"}), 400
    result = predict_url(phishing_clf, url)
    return jsonify(result)


@app.route('/simulate', methods=['POST'])
def simulate():
    """Lets the dashboard trigger a fresh attack simulation on demand."""
    global monitor
    monitor = NetworkMonitor()
    simulate_traffic(monitor)
    return jsonify({"status": "simulation complete", "alert_count": len(monitor.get_alerts())})


@app.route('/', methods=['GET'])
def dashboard():
    with open('dashboard.html', 'r') as f:
        return f.read()


if __name__ == '__main__':
    app.run(port=5001, debug=True, use_reloader=False)
