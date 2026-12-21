
import sqlite3
import tempfile
from pathlib import Path


def main():

    with tempfile.TemporaryDirectory() as temp_dir:

        database = Path(temp_dir) / "webhook_test.db"

        connection = sqlite3.connect(database)

        try:
            connection.execute("""
                CREATE TABLE payment_state (
                    payment_id TEXT PRIMARY KEY,
                    payment_status TEXT,
                    event_created_at TEXT,
                    latest_event_id TEXT
                )
            """)

            # Newer successful event arrives first.
            connection.execute("""
                INSERT INTO payment_state
                VALUES (?, ?, ?, ?)
            """, (
                "pay_TEST001",
                "CAPTURED",
                "2026-11-10T10:05:00+00:00",
                "evt_newer"
            ))

            # Older failed event arrives later.
            connection.execute("""
                INSERT INTO payment_state
                VALUES (?, ?, ?, ?)

                ON CONFLICT(payment_id) DO UPDATE SET
                    payment_status = excluded.payment_status,
                    event_created_at = excluded.event_created_at,
                    latest_event_id = excluded.latest_event_id

                WHERE excluded.event_created_at >
                    payment_state.event_created_at
            """, (
                "pay_TEST001",
                "FAILED",
                "2026-11-10T10:02:00+00:00",
                "evt_older"
            ))

            connection.commit()

            result = connection.execute("""
                SELECT payment_status, event_created_at
                FROM payment_state
                WHERE payment_id = ?
            """, ("pay_TEST001",)).fetchone()

            print("\nOUT-OF-ORDER WEBHOOK TEST")
            print("Payment ID: pay_TEST001")
            print("Final payment status:", result[0])
            print("Latest event timestamp:", result[1])

            assert result[0] == "CAPTURED"

            print("\nPASS: Older failed event did not overwrite newer captured event.")

        finally:
            connection.close()


if __name__ == "__main__":
    main()
