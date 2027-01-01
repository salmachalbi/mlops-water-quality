from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)

WATER = {"ph": 7, "Hardness": 196, "Solids": 20000, "Chloramines": 7,
         "Sulfate": 333, "Conductivity": 420, "Organic_carbon": 14,
         "Trihalomethanes": 66, "Turbidity": 4}

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}

def test_predict():
    r = client.post("/predict", json=WATER)
    assert r.status_code == 200
    assert r.json()["potability"] in (0, 1)

def test_missing_value():
    r = client.post("/predict", json={**WATER, "ph": None})
    assert r.status_code == 200

def test_invalid_ph():
    r = client.post("/predict", json={**WATER, "ph": 20})
    assert r.status_code == 422

def test_missing_field():
    payload = {k: v for k, v in WATER.items() if k != "Hardness"}
    r = client.post("/predict", json=payload)
    assert r.status_code == 422

def test_info():
    r = client.get("/info")
    assert r.status_code == 200
    assert r.json()["model"] == "water-model"