import pytest

from app.app import create_app
from src.pipeline.prediction_pipeline import PredictionPipeline
from src.utils import clean_text


def test_clean_text():
    raw = "LOVED it!!! I bought 3 of these :) Very GOOD."
    assert clean_text(raw) == "loved it i bought of these very good"


def test_pipeline_returns_expected_shape():
    out = PredictionPipeline().predict(["Great product great price highly recommend to everyone"])
    assert set(out[0]) == {"label", "is_fake", "fake_score"}
    assert 0.0 <= out[0]["fake_score"] <= 1.0


@pytest.fixture()
def client():
    return create_app().test_client()


def test_health(client):
    assert client.get("/health").get_json()["status"] == "ok"


def test_predict(client):
    text = "Arrived late and the box was crushed, but the lamp works fine."
    r = client.post("/predict", json={"text": text})
    assert r.status_code == 200 and r.get_json()["label"] in {"fake", "genuine"}


def test_batch_and_validation(client):
    ok = client.post("/predict/batch", json={"reviews": ["nice product, works well", "terrible, broke fast"]})
    assert len(ok.get_json()["results"]) == 2
    assert client.post("/predict/batch", json={"reviews": []}).status_code == 400
    assert client.post("/predict", json={"text": 5}).status_code == 400
    assert client.post("/predict", json={"text": "x" * 6000}).status_code == 400


def test_api_key_enforced(monkeypatch):
    monkeypatch.setenv("REVIEWSHIELD_API_KEY", "secret")
    c = create_app().test_client()
    body = {"text": "decent value for the price"}
    assert c.post("/predict", json=body).status_code == 401
    assert c.post("/predict", json=body, headers={"X-API-Key": "secret"}).status_code == 200
