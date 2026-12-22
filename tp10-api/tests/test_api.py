from fastapi.testclient import TestClient

from api.main import app

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["modele_charge"]


def test_prediction_benali():
    with TestClient(app) as client:
        response = client.post("/v1/predict", json=BENALI)
    assert response.status_code == 200
    assert response.json()["probabilite"] == 0.8899
    assert response.json()["version_modele"] == "1.0.0"


def test_montant_negatif():
    with TestClient(app) as client:
        response = client.post("/v1/predict", json=dict(BENALI, montant=-5))
    assert response.status_code == 422


def test_champ_manquant():
    corps = {champ: valeur for champ, valeur in BENALI.items() if champ != "nuit"}
    with TestClient(app) as client:
        response = client.post("/v1/predict", json=corps)
    assert response.status_code == 422


def test_champ_inconnu():
    with TestClient(app) as client:
        response = client.post("/v1/predict", json=dict(BENALI, pays="MA"))
    assert response.status_code == 422
