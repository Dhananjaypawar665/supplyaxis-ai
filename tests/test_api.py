import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from supplyaxis_ai import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "local")

    seed = (
        Path(__file__).resolve().parents[1]
        / "data" / "shipments.json"
    )

    shutil.copy2(seed, tmp_path / "shipments.json")
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(
        storage, "PLAN_DIR", tmp_path / "plans"
    )


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_dashboard():
    response = client.get("/api/dashboard")
    assert response.json()["total_shipments"] == 4


def test_list_shipments():
    response = client.get("/api/shipments")
    assert response.json()["count"] == 4


def test_missing_shipment():
    response = client.get("/api/shipments/UNKNOWN")
    assert response.status_code == 404


def test_route():
    response = client.get("/api/routes/SHP-001")
    assert response.status_code == 200
    assert response.json()["distance_km"] == 190


def test_save_and_retrieve_plan():
    response = client.post("/api/plans/SHP-001")
    assert response.status_code == 201

    plans = client.get("/api/plans").json()
    assert plans["count"] == 1


def test_create_shipment():
    response = client.post(
        "/api/shipments",
        json={
            "origin": "Nashik",
            "destination": "Pune",
            "cargo": "Electronics",
            "weight_kg": 500,
            "deadline_hours": 8,
            "delay_hours": 0
        }
    )

    assert response.status_code == 201
    shipment = response.json()["shipment"]
    assert shipment["status"] == "Pending"


def test_invalid_shipment():
    response = client.post(
        "/api/shipments",
        json={
            "origin": "Nashik",
            "destination": "Pune",
            "cargo": "Electronics",
            "weight_kg": -500,
            "deadline_hours": 8,
            "delay_hours": 0
        }
    )

    assert response.status_code == 422


def test_status_confirmation():
    response = client.patch(
        "/api/shipments/SHP-002/status",
        json={
            "new_status": "In Transit",
            "confirmed": False
        }
    )

    assert response.status_code == 400
