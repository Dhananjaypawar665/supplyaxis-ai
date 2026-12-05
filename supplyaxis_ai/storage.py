import os
import json
import boto3
from pathlib import Path
from decimal import Decimal

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PLAN_DIR = DATA_DIR / "delivery_plans"


def storage_mode():
    mode = os.getenv("STORAGE_BACKEND", "local").lower()

    if mode not in ("local", "dynamodb"):
        raise ValueError("Invalid storage backend")

    return mode


def get_table(table_name):
    dynamodb = boto3.resource(
        "dynamodb",
        region_name=os.getenv("AWS_REGION", "ap-south-1")
    )
    return dynamodb.Table(table_name)


def shipments_table():
    return get_table(
        os.getenv(
            "SHIPMENTS_TABLE",
            "supplyaxis-shipments"
        )
    )


def plans_table():
    return get_table(
        os.getenv(
            "PLANS_TABLE",
            "supplyaxis-delivery-plans"
        )
    )


def to_dynamodb(data):
    return json.loads(
        json.dumps(data),
        parse_float=Decimal
    )


def from_dynamodb(data):
    def convert(value):
        if isinstance(value, Decimal):
            if value == value.to_integral_value():
                return int(value)
            return float(value)

        raise TypeError("Unsupported data type")

    return json.loads(
        json.dumps(data, default=convert)
    )


def scan_all(table):
    items = []
    options = {"ConsistentRead": True}

    while True:
        response = table.scan(**options)
        items.extend(response.get("Items", []))

        key = response.get("LastEvaluatedKey")

        if not key:
            break

        options["ExclusiveStartKey"] = key

    return from_dynamodb(items)


def read_shipments():
    if storage_mode() == "dynamodb":
        return scan_all(shipments_table())

    path = DATA_DIR / "local_shipments.json"

    if not path.exists():
        path = DATA_DIR / "shipments.json"

    return json.loads(path.read_text())


def save_plan(plan):
    if storage_mode() == "dynamodb":
        plans_table().put_item(
            Item=to_dynamodb(plan),
            ConditionExpression="attribute_not_exists(plan_id)"
        )
        return "AWS DynamoDB"

    PLAN_DIR.mkdir(parents=True, exist_ok=True)

    path = PLAN_DIR / f'{plan["plan_id"]}.json'

    path.write_text(
        json.dumps(plan, indent=2)
    )

    return "local filesystem"


def read_plans():
    if storage_mode() == "dynamodb":
        return scan_all(plans_table())

    return [
        json.loads(path.read_text())
        for path in sorted(PLAN_DIR.glob("*.json"))
    ]
