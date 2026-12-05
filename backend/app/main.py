import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, FiniteFloat

from supplyaxis_ai import storage
from supplyaxis_ai.logistics_tools import (
    list_shipments,
    get_shipment,
    plan_delivery,
    save_delivery_plan,
    list_delivery_plans,
    logistics_summary,
    build_network
)
from supplyaxis_ai.shipment_ops import (
    create_shipment,
    update_shipment_status
)

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

app = FastAPI(
    title="SupplyAxis AI",
    description="Logistics and Supply Chain Intelligence API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization"]
)


class ShipmentRequest(BaseModel):
    origin: str
    destination: str
    cargo: str = Field(min_length=1, max_length=200)
    weight_kg: FiniteFloat = Field(gt=0)
    deadline_hours: FiniteFloat = Field(gt=0)
    delay_hours: FiniteFloat = Field(ge=0)


class StatusRequest(BaseModel):
    new_status: str
    confirmed: bool = False


def validate_result(result):
    if result.get("status") == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "SupplyAxis AI",
        "storage": storage.storage_mode(),
        "version": "1.0.0"
    }


@app.get("/api/cities")
def cities():
    return {
        "cities": sorted(build_network().nodes),
        "source": "Simulated route network"
    }


@app.get("/api/dashboard")
def dashboard():
    return logistics_summary()


@app.get("/api/shipments")
def shipments():
    return list_shipments()


@app.get("/api/shipments/{shipment_id}")
def shipment_details(shipment_id: str):
    result = get_shipment(shipment_id)

    if result["status"] == "error":
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    return result


@app.post("/api/shipments", status_code=201)
def register_shipment(request: ShipmentRequest):
    return validate_result(
        create_shipment(**request.model_dump())
    )


@app.patch("/api/shipments/{shipment_id}/status")
def change_status(
    shipment_id: str,
    request: StatusRequest
):
    return validate_result(
        update_shipment_status(
            shipment_id,
            request.new_status,
            request.confirmed
        )
    )


@app.get("/api/routes/{shipment_id}")
def optimize_route(shipment_id: str):
    return validate_result(
        plan_delivery(shipment_id)
    )


@app.post("/api/plans/{shipment_id}", status_code=201)
def create_plan(shipment_id: str):
    return validate_result(
        save_delivery_plan(shipment_id)
    )


@app.get("/api/plans")
def delivery_plans():
    return list_delivery_plans()


from backend.app.copilot import router as copilot_router
app.include_router(copilot_router)


from backend.app.security import protect
app.middleware("http")(protect)


# Production frontend
from fastapi.staticfiles import StaticFiles

frontend_dir = (
    Path(__file__).resolve().parents[2]
    / "frontend" / "dist"
)

if frontend_dir.is_dir():
    app.mount(
        "/",
        StaticFiles(
            directory=str(frontend_dir),
            html=True
        ),
        name="frontend"
    )
