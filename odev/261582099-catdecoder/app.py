
import json
from pathlib import Path

from flask import Flask, render_template, request, jsonify
from router import route

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

with (BASE_DIR / "clips.json").open(
    encoding="utf-8"
) as file:
    clips = json.load(file)

CLIPS = {
    clip["clip_id"]: clip
    for clip in clips
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/clips", methods=["GET"])
def get_clips():
    return jsonify(clips)


@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        data = {}

    question = data.get("question", "")

    result = route(question)

    selected_clip = CLIPS.get(
        result["clip_id"],
        CLIPS["fallback"]
    )

    return jsonify({
        **result,
        "title": selected_clip["title"],
        "file": selected_clip["file"],
        "transcript": selected_clip["transcript"]
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "application": "CatDecoder"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
