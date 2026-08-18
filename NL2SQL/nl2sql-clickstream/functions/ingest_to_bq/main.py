"""
Cloud Function (Gen2, Pub/Sub-triggered).
Parses a clickstream event JSON payload and streams it into BigQuery.

Deploy with setup/03_deploy_function.sh
"""
import base64
import json
import os
import uuid
from datetime import datetime, timezone

from google.cloud import bigquery

PROJECT_ID = os.environ["PROJECT_ID"]
DATASET = os.environ.get("BQ_DATASET", "clickstream_analytics")
TABLE = os.environ.get("BQ_TABLE", "events")

bq_client = bigquery.Client(project=PROJECT_ID)
TABLE_REF = f"{PROJECT_ID}.{DATASET}.{TABLE}"

REQUIRED_FIELDS = ["event_type"]


def ingest_clickstream_event(cloud_event):
    """Entry point for the Pub/Sub-triggered Cloud Function (CloudEvents format)."""
    payload_b64 = cloud_event.data["message"]["data"]
    payload = json.loads(base64.b64decode(payload_b64).decode("utf-8"))

    for field in REQUIRED_FIELDS:
        if field not in payload:
            print(f"Dropping malformed event, missing '{field}': {payload}")
            return

    row = {
        "event_id": payload.get("event_id", str(uuid.uuid4())),
        "event_time": payload.get(
            "event_time", datetime.now(timezone.utc).isoformat()
        ),
        "user_id": payload.get("user_id"),
        "session_id": payload.get("session_id"),
        "event_type": payload.get("event_type"),
        "page_url": payload.get("page_url"),
        "product_id": payload.get("product_id"),
        "product_category": payload.get("product_category"),
        "price": payload.get("price"),
        "quantity": payload.get("quantity"),
        "device_type": payload.get("device_type"),
        "country": payload.get("country"),
        "referrer": payload.get("referrer"),
    }

    errors = bq_client.insert_rows_json(TABLE_REF, [row])
    if errors:
        # Raising causes Pub/Sub to retry delivery.
        raise RuntimeError(f"BigQuery insert errors: {errors}")
