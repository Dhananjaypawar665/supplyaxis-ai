import json
import math
import os
import fcntl
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4

from botocore.exceptions import ClientError
from supplyaxis_ai import storage
from supplyaxis_ai.logistics_tools import build_network


def now():
    return datetime.now(timezone.utc).isoformat()


def error(message):
    return {"status": "error", "message": message}


@contextmanager
def local_lock():
    path = storage.DATA_DIR / "shipments.lock"

    with path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def write_local(records):
    path = storage.DATA_DIR / "local_shipments.json"

    with tempfile.NamedTemporaryFile(
        mode="w",
        dir=storage.DATA_DIR,
        delete=False
    ) as file:
        json.dump(records, file, indent=2)
        temporary = file.name

    os.replace(temporary, path)


def create_shipment(
    origin: str,
    destination: str,
    cargo: str,
    weight_kg: float,
    deadline_hours: float,
    delay_hours: float
) -> dict:
    """Register a new shipment with delivery details."""

    origin = origin.strip().title()
    destination = destination.strip().title()
    cargo = cargo.strip()

    cities = list(build_network().nodes)

    if origin not in cities or destination not in cities:
        return error(
            "Supported cities: " + ", ".join(sorted(cities))
        )

    if origin == destination:
        return error("Origin and destination must differ")

    if not cargo:
        return error("Cargo description is required")

    if not all(math.isfinite(x) for x in [
        weight_kg, deadline_hours, delay_hours
    ]):
        return error("Numeric values must be finite")

    if weight_kg <= 0 or deadline_hours <= 0:
        return error("Weight and deadline must be positive")

    if delay_hours < 0:
        return error("Delay cannot be negative")

    shipment = {
        "shipment_id": "SHP-" + uuid4().hex[:12].upper(),
        "origin": origin,
        "destination": destination,
        "cargo": cargo,
        "weight_kg": weight_kg,
        "status": "Pending",
        "deadline_hours": deadline_hours,
        "delay_hours": delay_hours,
        "created_at": now(),
        "updated_at": now(),
        "source": "user_entered"
    }

    if storage.storage_mode() == "dynamodb":
        storage.shipments_table().put_item(
            Item=storage.to_dynamodb(shipment),
            ConditionExpression="attribute_not_exists(shipment_id)"
        )
    else:
        with local_lock():
            records = storage.read_shipments()
            records.append(shipment)
            write_local(records)

    return {
        "status": "success",
        "message": "Shipment created",
        "storage": storage.storage_mode(),
        "shipment": shipment
    }


def update_shipment_status(
    shipment_id: str,
    new_status: str,
    confirmed: bool
) -> dict:
    """Update an existing shipment after user confirmation."""

    if not confirmed:
        return error("Explicit user confirmation is required")

    shipment_id = shipment_id.strip().upper()

    statuses = {
        "pending": "Pending",
        "in transit": "In Transit",
        "delivered": "Delivered"
    }

    new_status = statuses.get(new_status.strip().lower())

    if new_status not in ("In Transit", "Delivered"):
        return error("Invalid target status")

    previous_status = {
        "In Transit": "Pending",
        "Delivered": "In Transit"
    }[new_status]

    timestamp = now()

    if storage.storage_mode() == "dynamodb":
        try:
            result = storage.shipments_table().update_item(
                Key={"shipment_id": shipment_id},
                UpdateExpression=(
                    "SET #s = :new, updated_at = :timestamp"
                ),
                ConditionExpression=(
                    "attribute_exists(shipment_id) AND #s = :old"
                ),
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={
                    ":new": new_status,
                    ":old": previous_status,
                    ":timestamp": timestamp
                },
                ReturnValues="ALL_NEW"
            )

            shipment = storage.from_dynamodb(
                result["Attributes"]
            )

        except ClientError as exc:
            if exc.response["Error"]["Code"] == \
                    "ConditionalCheckFailedException":
                return error(
                    "Shipment not found or invalid status transition"
                )
            raise

    else:
        with local_lock():
            records = storage.read_shipments()

            shipment = next(
                (
                    s for s in records
                    if s["shipment_id"] == shipment_id
                ),
                None
            )

            if shipment is None:
                return error("Shipment not found")

            if shipment["status"] != previous_status:
                return error("Invalid status transition")

            shipment["status"] = new_status
            shipment["updated_at"] = timestamp

            write_local(records)

    return {
        "status": "success",
        "message": "Shipment status updated",
        "storage": storage.storage_mode(),
        "shipment": shipment
    }
