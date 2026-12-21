
import sqlite3
from pathlib import Path

from backend.database.connection import SessionLocal, create_tables
from backend.database.models import PaymentState


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DB = PROJECT_ROOT / "output" / "webhook_events.db"


def main():
    print("Starting payment state migration...")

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
                payment_id,
                order_id,
                gateway,
                payment_status,
                amount_paise,
                event_created_at,
                latest_event_id
            FROM payment_state
            ORDER BY payment_id
        """).fetchall()

        imported = 0
        skipped = 0

        for row in rows:
            existing = session.get(
                PaymentState,
                row["payment_id"]
            )

            if existing:
                skipped += 1
                continue

            payment_state = PaymentState(
                payment_id=row["payment_id"],
                order_id=row["order_id"],
                gateway=row["gateway"],
                payment_status=row["payment_status"],
                amount_paise=row["amount_paise"],
                event_created_at=row["event_created_at"],
                latest_event_id=row["latest_event_id"],
            )

            session.add(payment_state)
            imported += 1

        session.commit()

        total = session.query(PaymentState).count()

        print("\nPAYMENT STATE MIGRATION SUMMARY")
        print("Source payment states:", len(rows))
        print("New records imported:", imported)
        print("Existing records skipped:", skipped)
        print("Total payment states in main database:", total)

        print("\nPayment state migration completed successfully.")

    except Exception as error:
        session.rollback()
        print("\nPAYMENT STATE MIGRATION FAILED:", error)
        raise

    finally:
        session.close()
        source.close()


if __name__ == "__main__":
    main()
