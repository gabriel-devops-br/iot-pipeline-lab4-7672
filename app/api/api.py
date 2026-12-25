from flask import Flask, jsonify
from app.database.db import init_db, get_summary

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "device_id": "iot-device-7672"
    }), 200

@app.route("/summary", methods=["GET"])
def summary():
    try:
        data = get_summary()
        return jsonify(data), 200
    except Exception as error:
        app.logger.exception("Erro ao consultar resumo")
        return jsonify({
            "error": "Não foi possível consultar os dados."
        }), 500

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080, debug=False)
