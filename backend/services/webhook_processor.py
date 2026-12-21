
import json
import sqlite3

from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "output" / "webhook_events.db"


def normalize_timestamp(value):
    """Convert an event timestamp to a consistent UTC timestamp."""

    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return timestamp.astimezone(timezone.utc).isoformat()


def to_paise(amount):
    """Convert a rupee amount into integer paise."""

    return int(Decimal(str(amount)) * 100)


def initialize_payment_state_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS payment_state (
            payment_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            gateway TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            amount_paise INTEGER NOT NULL,
            event_created_at TEXT NOT NULL,
            latest_event_id TEXT NOT NULL
        )
    """)


def process_payment_events():
    """Build the latest payment state from verified webhook events."""

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.row_factory = sqlite3.Row

        initialize_payment_state_table(connection)

        rows = connection.execute("""
            SELECT event_id, event_type, created_at, payload_json
            FROM webhook_events
            WHERE event_type IN (
                'payment.captured',
                'payment.failed'
            )
        """).fetchall()

        processed = 0

        for row in rows:

            event = json.loads(row["payload_json"])
            data = event["data"]

            payment_id = str(data["payment_id"])
            order_id = str(data["order_id"])
            gateway = str(data["gateway"]).lower()

            amount_paise = to_paise(data["amount"])
            event_time = normalize_timestamp(row["created_at"])

            if row["event_type"] == "payment.captured":
                status = "CAPTURED"
            else:
                status = "FAILED"

            connection.execute("""
                INSERT INTO payment_state (
                    payment_id,
                    order_id,
                    gateway,
                    payment_status,
                    amount_paise,
                    event_created_at,
                    latest_event_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(payment_id) DO UPDATE SET
                    order_id = excluded.order_id,
                    gateway = excluded.gateway,
                    payment_status = excluded.payment_status,
                    amount_paise = excluded.amount_paise,
                    event_created_at = excluded.event_created_at,
                    latest_event_id = excluded.latest_event_id

                WHERE
                    excluded.event_created_at >
                    payment_state.event_created_at

                    OR (
                        excluded.event_created_at =
                        payment_state.event_created_at

                        AND excluded.latest_event_id >
                        payment_state.latest_event_id
                    )
            """, (
                payment_id,
                order_id,
                gateway,
                status,
                amount_paise,
                event_time,
                row["event_id"]
            ))

            processed += 1

        connection.commit()

        states = connection.execute("""
            SELECT payment_status, COUNT(*) AS total
            FROM payment_state
            GROUP BY payment_status
        """).fetchall()

        print("\nWEBHOOK PAYMENT STATE SUMMARY")
        print("Payment events processed:", processed)
        print("Unique payment IDs:", connection.execute(
            "SELECT COUNT(*) FROM payment_state"
        ).fetchone()[0])

        for state in states:
            print(state["payment_status"], ":", state["total"])


if __name__ == "__main__":
    process_payment_events()

