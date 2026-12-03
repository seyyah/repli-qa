from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, RequestEntityTooLarge, UnsupportedMediaType

from router import CATALOG, fallback, route

load_dotenv(Path(__file__).with_name(".env"))
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8192


@app.get("/")
def index():
    public_clips = [{key: value for key, value in clip.items() if key != "terms"}
                    for clip in CATALOG]
    return render_template("index.html", clips=public_clips)


@app.post("/api/route")
def choose_clip():
    started = perf_counter()
    status = 200
    try:
        payload = request.get_json()
    except (BadRequest, RequestEntityTooLarge, UnsupportedMediaType):
        status = 400
        result = fallback("Soru geçerli bir JSON isteği olarak okunamadı.")
    else:
        result = route(payload.get("question") if isinstance(payload, dict) else None)
    response = jsonify(result)
    response.headers["X-Route-Ms"] = f"{(perf_counter() - started) * 1000:.2f}"
    return response, status


if __name__ == "__main__":
    app.run()
