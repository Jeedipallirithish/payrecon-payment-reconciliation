
import sqlite3
import json
from pathlib import Path
from datetime import datetime

from sqlalchemy import select

from backend.database.connection import SessionLocal, create_tables
from backend.database.models import WebhookEvent


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DB = PROJECT_ROOT / "output" / "webhook_events.db"


def parse_datetime(value):
    """Convert ISO timestamp text into a Python datetime."""
    if not value:
        return None

    result = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    # SQLite DateTime columns use naive datetimes here.
    return result.replace(tzinfo=None)


def main():
    print("Starting webhook event migration...")

    if not SOURCE_DB.exists():
        raise FileNotFoundError(
            f"Webhook database not found: {SOURCE_DB}"
        )

    create_tables()

    source = sqlite3.connect(SOURCE_DB)
    source.row_factory = sqlite3.Row

    session = SessionLocal()

    try:
        rows = source.execute("""
            SELECT
                event_id,
                body_hash,
                event_type,
                created_at,
                received_at,
                payload_json
            FROM webhook_events
            ORDER BY event_id
        """).fetchall()

        imported = 0
        skipped = 0

        for row in rows:
            existing = session.get(
                WebhookEvent,
                row["event_id"]
            )

            if existing:
                skipped += 1
                continue

            # Validate that the stored payload is valid JSON.
            json.loads(row["payload_json"])

            event = WebhookEvent(
                event_id=row["event_id"],
                body_hash=row["body_hash"],
                event_type=row["event_type"],
                created_at=parse_datetime(row["created_at"]),
                received_at=parse_datetime(row["received_at"]),
                payload_json=row["payload_json"],
            )

            session.add(event)
            imported += 1

        session.commit()

        total = session.query(WebhookEvent).count()

        print("\nWEBHOOK MIGRATION SUMMARY")
        print("Source events:", len(rows))
        print("New events imported:", imported)
        print("Existing events skipped:", skipped)
        print("Total events in main database:", total)

        print("\nWebhook migration completed successfully.")

    except Exception as error:
        session.rollback()
        print("\nWEBHOOK MIGRATION FAILED:", error)
        raise

    finally:
        session.close()
        source.close()


if __name__ == "__main__":
    main()
