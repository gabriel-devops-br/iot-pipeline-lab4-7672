from flask import Flask, jsonify

app = Flask(__name__)

SUMMARY = {
    "device_id": "iot-device-7672",
    "total_received": 4,
    "total_events": 2,
    "total_processed": 2,
    "duplicates": 1,
    "invalid": 1
}

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "IoT Pipeline Lab 4",
        "status": "online",
        "endpoints": ["/health", "/summary"]
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "device_id": "iot-device-7672",
        "status": "online"
    })

@app.route("/summary", methods=["GET"])
def summary():
    return jsonify(SUMMARY)
