
import json
from pathlib import Path

from flask import Flask, render_template, request, jsonify
from router import route

app = Flask(__name__)
@app.after_request
def add_cors_headers(response):

    response.headers["Access-Control-Allow-Origin"] = (
        "https://ceyylmz.github.io"
    )

    response.headers["Access-Control-Allow-Headers"] = (
        "Content-Type"
    )

    response.headers["Access-Control-Allow-Methods"] = (
        "GET, POST, OPTIONS"
    )

    return response

BASE_DIR = Path(__file__).resolve().parent

with (BASE_DIR / "catalog.json").open(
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

    metrics = {}

    result = route(question, metrics=metrics)

    selected_clip = CLIPS.get(
        result["clip_id"],
        CLIPS["fallback"]
    )

    return jsonify({
        **result,
        "title": selected_clip["title"],
        "file": selected_clip["file"],
        "transcript": selected_clip["transcript"],
        "source_url": selected_clip.get("source_url"),
        "start_s": selected_clip["start_s"],
        "end_s": selected_clip["end_s"],
        "source_range_verified": selected_clip.get(
            "source_range_verified", False
        ),
        "usage": metrics
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "application": "CatDecoder",
        "version": "2.0",
        "educational_clips": len([
            clip for clip in clips
            if clip["clip_id"] not in (
                "waiting", "fallback"
            )
        ])
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
