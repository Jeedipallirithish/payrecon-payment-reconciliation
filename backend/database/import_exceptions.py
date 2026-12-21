
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from sqlalchemy import select, func

from backend.database.connection import SessionLocal, create_tables
from backend.database.models import ReconciliationException


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = PROJECT_ROOT / "output" / "exceptions.csv"


def to_paise(value):
    """Convert rupees to integer paise without float errors."""
    amount = Decimal(str(value))
    return int(
        (amount * 100).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def clean_value(value):
    """Convert empty CSV values into None."""
    if value is None or value.strip() == "":
        return None

    return value.strip()


def main():
    print("Starting reconciliation exception import...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Exceptions CSV not found: {SOURCE_FILE}"
        )

    create_tables()
    session = SessionLocal()

    imported = 0
    skipped = 0

    try:
        with SOURCE_FILE.open(
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            expected_columns = {
                "issue_type",
                "order_id",
                "payment_id",
                "amount",
                "explanation",
            }

            if set(reader.fieldnames or []) != expected_columns:
                raise ValueError(
                    f"Unexpected CSV columns: {reader.fieldnames}"
                )

            for row in reader:
                issue_type = row["issue_type"].strip()
                order_id = clean_value(row["order_id"])
                payment_id = clean_value(row["payment_id"])
                amount_paise = to_paise(row["amount"])
                explanation = row["explanation"].strip()

                existing = session.scalar(
                    select(ReconciliationException).where(
                        ReconciliationException.issue_type == issue_type,
                        ReconciliationException.order_id == order_id,
                        ReconciliationException.payment_id == payment_id,
                        ReconciliationException.amount_paise == amount_paise,
                        ReconciliationException.explanation == explanation,
                    )
                )

                if existing:
                    skipped += 1
                    continue

                exception = ReconciliationException(
                    issue_type=issue_type,
                    order_id=order_id,
                    payment_id=payment_id,
                    amount_paise=amount_paise,
                    explanation=explanation,
                )

                session.add(exception)
                imported += 1

        session.commit()

        total_records = session.scalar(
            select(func.count()).select_from(
                ReconciliationException
            )
        )

        total_paise = session.scalar(
            select(
                func.coalesce(
                    func.sum(ReconciliationException.amount_paise),
                    0
                )
            )
        )

        print("\nEXCEPTION IMPORT SUMMARY")
        print("Source CSV records: 25")
        print("New records imported:", imported)
        print("Existing records skipped:", skipped)
        print("Total exceptions in database:", total_records)
        print(
            "Total exception amount: ₹"
            f"{Decimal(total_paise) / Decimal(100):,.2f}"
        )

        print("\nException import completed successfully.")

    except Exception as error:
        session.rollback()
        print("\nEXCEPTION IMPORT FAILED:", error)
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()
