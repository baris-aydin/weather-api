import json
import pytest
import respx
from httpx import Response
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import VC_API_KEY

client = TestClient(app)

@pytest.fixture
def sample_payload():
    return {
        "resolvedAddress": "Ottawa, ON",
        "address": "Ottawa",
        "timezone": "America/Toronto",
        "currentConditions": {"temp": 2.0, "conditions": "Cloudy"}
    }

@respx.mock
def test_weather_proxy(sample_payload, monkeypatch):
    # skip if api key missing in env; we mock anyway but app checks.
    monkeypatch.setenv("VC_API_KEY", "dummy")
    from importlib import reload
    from app.core import config as cfg
    reload(cfg)

    # mock upstream
    route = respx.get(
        "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/Ottawa"
    ).mock(return_value=Response(200, json={
        "resolvedAddress": "Ottawa, ON",
        "address": "Ottawa",
        "timezone": "America/Toronto",
        "currentConditions": {"temp": 2.0, "conditions": "Cloudy"}
    }))

    r = client.get("/weather?city=Ottawa&unit=metric")
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["city"] == "Ottawa"
    assert data["payload"]["currentConditions"]["temp"] == 2.0

def test_health():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["ok"] is True
