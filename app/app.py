"""ReviewShield REST API.

Run locally:   python -m app.app
Production:    gunicorn app.app:app   (see Dockerfile)
"""
import hmac
import os
from functools import wraps

from flask import Flask, jsonify, request
from flask_cors import CORS

from src.logger import logger
from src.pipeline.prediction_pipeline import get_pipeline
from src.utils import load_config


def create_app() -> Flask:
    app = Flask(__name__)
    cfg = load_config()["api"]
    api_key = os.getenv("REVIEWSHIELD_API_KEY", "")
    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")]
    CORS(app, origins=origins)

    def require_key(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if api_key and not hmac.compare_digest(request.headers.get("X-API-Key", ""), api_key):
                return jsonify(error="invalid or missing API key"), 401
            return fn(*args, **kwargs)
        return wrapper

    def validate(text):
        if not isinstance(text, str):
            return "each review must be a string"
        n = len(text.strip())
        if n < cfg["min_review_chars"]:
            return "review is too short"
        if n > cfg["max_review_chars"]:
            return f"review exceeds {cfg['max_review_chars']} characters"
        return None

    @app.get("/health")
    def health():
        return jsonify(status="ok", model_loaded=get_pipeline() is not None)

    @app.post("/predict")
    @require_key
    def predict():
        body = request.get_json(silent=True) or {}
        text = body.get("text")
        if (err := validate(text)):
            return jsonify(error=err), 400
        return jsonify(get_pipeline().predict([text])[0])

    @app.post("/predict/batch")
    @require_key
    def predict_batch():
        body = request.get_json(silent=True) or {}
        reviews = body.get("reviews")
        if not isinstance(reviews, list) or not reviews:
            return jsonify(error="'reviews' must be a non-empty list"), 400
        if len(reviews) > cfg["max_reviews_per_request"]:
            return jsonify(error=f"max {cfg['max_reviews_per_request']} reviews per request"), 400
        for r in reviews:
            if (err := validate(r)):
                return jsonify(error=err), 400
        results = get_pipeline().predict(reviews)
        logger.info("Scored %d reviews (%d flagged)", len(results), sum(r["is_fake"] for r in results))
        return jsonify(results=results)

    @app.errorhandler(Exception)
    def on_error(e):
        logger.exception("Unhandled error")
        return jsonify(error="internal server error"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=os.getenv("FLASK_DEBUG") == "1")
