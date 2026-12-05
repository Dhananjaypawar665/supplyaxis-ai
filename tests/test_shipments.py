import shutil
from pathlib import Path

import pytest

from supplyaxis_ai import storage
from supplyaxis_ai.shipment_ops import (
    create_shipment,
    update_shipment_status
)
from supplyaxis_ai.logistics_tools import (
    get_shipment,
    plan_delivery
)


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "local")

    seed = (
        Path(__file__).resolve().parents[1]
        / "data" / "shipments.json"
    )

    shutil.copy2(seed, tmp_path / "shipments.json")
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)


def new_shipment():
    return create_shipment(
        "Nashik", "Pune", "Electronics",
        500, 8, 0
    )["shipment"]


def test_create_shipment():
    shipment = new_shipment()
    assert shipment["status"] == "Pending"


def test_retrieve_shipment():
    shipment = new_shipment()
    result = get_shipment(shipment["shipment_id"])
    assert result["status"] == "success"


def test_invalid_city():
    result = create_shipment(
        "London", "Pune", "Electronics", 500, 8, 0
    )
    assert result["status"] == "error"


def test_invalid_weight():
    result = create_shipment(
        "Nashik", "Pune", "Electronics", -10, 8, 0
    )
    assert result["status"] == "error"


def test_confirmation_required():
    shipment = new_shipment()

    result = update_shipment_status(
        shipment["shipment_id"],
        "In Transit",
        False
    )

    assert result["status"] == "error"


def test_valid_status_update():
    shipment = new_shipment()

    result = update_shipment_status(
        shipment["shipment_id"],
        "In Transit",
        True
    )

    assert result["shipment"]["status"] == "In Transit"


def test_invalid_status_transition():
    shipment = new_shipment()

    result = update_shipment_status(
        shipment["shipment_id"],
        "Delivered",
        True
    )

    assert result["status"] == "error"


def test_new_shipment_route():
    shipment = new_shipment()
    plan = plan_delivery(shipment["shipment_id"])
    assert plan["distance_km"] == 190


def test_complete_delivery():
    shipment = new_shipment()
    sid = shipment["shipment_id"]

    update_shipment_status(sid, "In Transit", True)
    result = update_shipment_status(sid, "Delivered", True)

    assert result["shipment"]["status"] == "Delivered"
    assert plan_delivery(sid)["status"] == "error"
