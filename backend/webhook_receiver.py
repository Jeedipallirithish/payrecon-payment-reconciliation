
import os
import json
import hmac
import hashlib
import sqlite3

from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException


app = FastAPI(title="Payment Reconciliation Webhook Receiver")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "output" / "webhook_events.db"

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

ALLOWED_EVENTS = {
    "payment.captured",
    "payment.failed",
    "refund.processed",
    "refund.failed",
}


def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS webhook_events (
                event_id TEXT PRIMARY KEY,
                body_hash TEXT NOT NULL,
                event_type TEXT NOT NULL,
                created_at TEXT NOT NULL,
                received_at TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
        """)


initialize_database()


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/webhooks/payments")
async def receive_payment_webhook(request: Request):

    if not WEBHOOK_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Webhook secret is not configured"
        )

    event_id = request.headers.get("X-Event-Id")
    signature = request.headers.get("X-Signature")

    if not event_id or not signature:
        raise HTTPException(
            status_code=401,
            detail="Missing webhook authentication headers"
        )

    # Read the exact bytes sent by the gateway.
    raw_body = await request.body()

    # Calculate the expected HMAC signature.
    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    # Never process an event before verifying its signature.
    if not hmac.compare_digest(expected_signature, signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    # Parse JSON only after signature verification.
    try:
        event = json.loads(raw_body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    if not isinstance(event, dict):
        raise HTTPException(status_code=400, detail="Invalid event structure")

    if event.get("id") != event_id:
        raise HTTPException(
            status_code=400,
            detail="Event ID header does not match payload"
        )

    event_type = event.get("type")

    if event_type not in ALLOWED_EVENTS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported event type"
        )

    data = event.get("data")

    if not isinstance(data, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid event data"
        )

    required_fields = ["gateway", "payment_id", "order_id", "amount"]

    if any(not data.get(field) for field in required_fields):
        raise HTTPException(
            status_code=400,
            detail="Missing required payment fields"
        )

    created_at = event.get("created_at")

    if not isinstance(created_at, str) or not created_at:
        raise HTTPException(
            status_code=400,
            detail="Missing event creation time"
        )

    body_hash = hashlib.sha256(raw_body).hexdigest()
    received_at = datetime.now(timezone.utc).isoformat()
    payload_json = json.dumps(event, separators=(",", ":"))

    # Store each verified event exactly once.
    with sqlite3.connect(DATABASE_PATH) as connection:

        existing = connection.execute(
            """
            SELECT body_hash
            FROM webhook_events
            WHERE event_id = ?
            """,
            (event_id,)
        ).fetchone()

        if existing:
            if existing[0] == body_hash:
                return {
                    "status": "duplicate_ignored",
                    "event_id": event_id
                }

            raise HTTPException(
                status_code=409,
                detail="Event ID reused with different payload"
            )

        connection.execute(
            """
            INSERT INTO webhook_events (
                event_id,
                body_hash,
                event_type,
                created_at,
                received_at,
                payload_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                body_hash,
                event_type,
                created_at,
                received_at,
                payload_json
            )
        )

    return {
        "status": "accepted",
        "event_id": event_id,
        "event_type": event_type
    }
