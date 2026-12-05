
import json
from pathlib import Path
from uuid import uuid4
from collections import Counter
import networkx as nx
from supplyaxis_ai import storage

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PLAN_DIR = DATA_DIR / "delivery_plans"


def list_shipments() -> dict:
    """Retrieve stored shipment records."""
    records = storage.read_shipments()

    return {
        "status": "success",
        "source": storage.storage_mode(),
        "count": len(records),
        "shipments": records
    }


def get_shipment(shipment_id: str) -> dict:
    """Retrieve shipment details using a shipment ID."""
    for shipment in list_shipments()["shipments"]:
        if shipment["shipment_id"] == shipment_id.strip().upper():
            return {
                "status": "success",
                "shipment": shipment
            }

    return {
        "status": "error",
        "message": "Shipment not found"
    }


def build_network():
    graph = nx.Graph()

    routes = [
        ("Nashik", "Pune", 210),
        ("Nashik", "Sangamner", 70),
        ("Sangamner", "Pune", 120),
        ("Nashik", "Mumbai", 170),
        ("Mumbai", "Pune", 150),
        ("Mumbai", "Surat", 285),
        ("Nashik", "Surat", 240)
    ]

    for origin, destination, distance in routes:
        graph.add_edge(
            origin,
            destination,
            weight=distance
        )

    return graph


def plan_delivery(shipment_id: str) -> dict:
    """Calculate shortest route, estimated time, cost and risk."""
    result = get_shipment(shipment_id)

    if result["status"] != "success":
        return result

    shipment = result["shipment"]

    if shipment["status"] == "Delivered":
        return {
            "status": "error",
            "message": "Shipment already delivered"
        }

    graph = build_network()

    origin = shipment["origin"]
    destination = shipment["destination"]

    route = nx.shortest_path(
        graph, origin, destination, weight="weight"
    )

    distance = nx.shortest_path_length(
        graph, origin, destination, weight="weight"
    )

    eta = distance / 50 + shipment["delay_hours"]
    cost = distance * 22

    if eta > shipment["deadline_hours"]:
        risk = "HIGH"
    elif eta >= shipment["deadline_hours"] * 0.8:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "status": "success",
        "shipment_id": shipment["shipment_id"],
        "route": route,
        "distance_km": distance,
        "estimated_hours": round(eta, 2),
        "estimated_cost_inr": cost,
        "deadline_hours": shipment["deadline_hours"],
        "risk": risk,
        "algorithm": "Dijkstra shortest path",
        "source": "Simulated route network, not live GPS",
        "average_speed_kmh": 50,
        "cost_per_km_inr": 22
    }


def save_delivery_plan(shipment_id: str) -> dict:
    """Calculate and persist a delivery plan."""
    plan = plan_delivery(shipment_id)

    if plan["status"] != "success":
        return plan

    plan["plan_id"] = "PLAN-" + uuid4().hex.upper()

    location = storage.save_plan(plan)

    return {
        "status": "success",
        "storage": location,
        "message": "Delivery plan saved",
        "plan": plan
    }


def list_delivery_plans() -> dict:
    """Retrieve previously saved delivery plans."""
    plans = storage.read_plans()

    return {
        "status": "success",
        "storage": storage.storage_mode(),
        "count": len(plans),
        "plans": plans
    }


def logistics_summary() -> dict:
    """Calculate shipment statistics and delivery risks."""
    shipments = list_shipments()["shipments"]
    statuses = Counter(s["status"] for s in shipments)

    risks = []

    for shipment in shipments:
        if shipment["status"] != "Delivered":
            plan = plan_delivery(shipment["shipment_id"])
            risks.append({
                "shipment_id": shipment["shipment_id"],
                "risk": plan["risk"]
            })

    return {
        "status": "success",
        "total_shipments": len(shipments),
        "status_breakdown": dict(statuses),
        "total_weight_kg": sum(
            s["weight_kg"] for s in shipments
        ),
        "delivery_risks": risks,
        "high_risk_count": sum(
            r["risk"] == "HIGH" for r in risks
        ),
        "source": storage.storage_mode()
    }
