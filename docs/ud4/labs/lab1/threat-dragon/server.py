"""Servidor minimo para servir el modelo de amenazas Threat Dragon (JSON)."""
from flask import Flask, send_from_directory, jsonify
import os, json

app = Flask(__name__)
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.json")

@app.route("/")
def index():
    return "<h2>Threat Dragon - LAB01</h2><a href='/model'>Ver modelo</a>"

@app.route("/model")
def model():
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH) as f:
            return jsonify(json.load(f))
    return jsonify({"info": "Crea model.json con tu modelo de amenazas"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
