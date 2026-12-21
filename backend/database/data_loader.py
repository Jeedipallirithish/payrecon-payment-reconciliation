
import pandas as pd
from pathlib import Path
from decimal import Decimal
from sqlalchemy import delete

from backend.database.connection import SessionLocal, create_tables
from backend.database.models import (
    Order,
    Payment,
    Settlement,
    Refund,
    Chargeback,
    CODRemittance,
    BankTransaction,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def to_paise(value):
    """Convert rupees to paise safely."""
    if pd.isna(value):
        return 0

    return int(Decimal(str(value)) * 100)


def parse_order_datetime(value):
    """Parse order timestamps."""
    if pd.isna(value):
        return None

    result = pd.to_datetime(value, utc=True)
    return result.to_pydatetime().replace(tzinfo=None)


def parse_razorpay_datetime(value):
    """Convert Razorpay Unix timestamps into datetime."""
    if pd.isna(value):
        return None

    result = pd.to_datetime(int(value), unit="s", utc=True)
    return result.to_pydatetime().replace(tzinfo=None)



def parse_cashfree_datetime(value):
    """Parse Cashfree timestamps with or without a time component."""
    if pd.isna(value):
        return None

    value = str(value).strip()

    for date_format in (
        "%d-%m-%Y %H:%M:%S",
        "%d/%m/%Y",
        "%d/%m/%Y %H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
    ):
        try:
            return pd.to_datetime(
                value,
                format=date_format
            ).to_pydatetime()
        except ValueError:
            continue

    raise ValueError(f"Unsupported Cashfree date format: {value}")


def load_orders(session):
    df = pd.read_csv(DATA_DIR / "store_orders.csv")

    for _, row in df.iterrows():
        session.add(
            Order(
                order_id=str(row["order_id"]),
                order_type=str(row["payment_method"]),
                total_paise=to_paise(row["total"]),
                financial_status=str(row["financial_status"]),
                created_at=parse_order_datetime(row["created_at"]),
            )
        )

    return len(df)


def load_payments(session):
    razorpay = pd.read_csv(DATA_DIR / "razorpay_payments.csv")
    cashfree = pd.read_csv(DATA_DIR / "cashfree_payments.csv")

    count = 0

    for _, row in razorpay.iterrows():
        session.add(
            Payment(
                payment_id=str(row["id"]),
                order_id=str(row["order_receipt"]),
                gateway="razorpay",
                status=str(row["status"]),
                amount_paise=to_paise(row["amount"] / 100),
                payment_time=parse_razorpay_datetime(row["created_at"]),
            )
        )
        count += 1

    for _, row in cashfree.iterrows():
        session.add(
            Payment(
                payment_id=str(row["cf_payment_id"]),
                order_id=str(row["order_id"]),
                gateway="cashfree",
                status=str(row["payment_status"]),
                amount_paise=to_paise(row["payment_amount"]),
                payment_time=parse_cashfree_datetime(row["payment_time"]),
            )
        )
        count += 1

    return count


def load_settlements(session):
    razorpay = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
    cashfree = pd.read_csv(DATA_DIR / "cashfree_settlements.csv")

    count = 0

    for _, row in razorpay.iterrows():
        session.add(
            Settlement(
                gateway="razorpay",
                settlement_id=str(row["settlement_id"]),
                transaction_type=str(row["type"]),
                reference_id=str(row["entity_id"]),
                amount_paise=to_paise(row["amount"] / 100),
                fee_paise=to_paise(row["fee"] / 100),
                tax_paise=to_paise(row["tax"] / 100),
                utr=str(row["utr"]),
                settlement_date=parse_order_datetime(row["settled_on"]),
            )
        )
        count += 1

    for _, row in cashfree.iterrows():
        session.add(
            Settlement(
                gateway="cashfree",
                settlement_id=str(row["settlement_id"]),
                transaction_type=str(row["transfer_type"]),
                reference_id=str(row["reference_id"]),
                amount_paise=to_paise(row["amount"]),
                fee_paise=to_paise(row["service_charge"]),
                tax_paise=to_paise(row["service_tax"]),
                utr=str(row["utr_no"]),
                settlement_date=parse_cashfree_datetime(row["settlement_date"]),
            )
        )
        count += 1

    return count


def load_refunds(session):
    df = pd.read_csv(DATA_DIR / "refunds.csv")

    for _, row in df.iterrows():
        session.add(
            Refund(
                refund_id=str(row["refund_id"]),
                payment_id=str(row["payment_id"]),
                order_id=str(row["order_id"]),
                gateway=str(row["gateway"]),
                status=str(row["status"]),
                amount_paise=to_paise(row["amount"]),
            )
        )

    return len(df)


def load_chargebacks(session):
    df = pd.read_csv(DATA_DIR / "chargebacks.csv")

    for _, row in df.iterrows():
        session.add(
            Chargeback(
                dispute_id=str(row["dispute_id"]),
                payment_id=str(row["payment_id"]),
                gateway=str(row["gateway"]),
                status=str(row["status"]),
                reason=str(row["reason"]),
                amount_paise=to_paise(row["amount"]),
                opened_at=parse_order_datetime(row["opened_at"]),
            )
        )

    return len(df)


def load_cod_remittances(session):
    df = pd.read_csv(DATA_DIR / "cod_remittances.csv")

    for _, row in df.iterrows():
        session.add(
            CODRemittance(
                order_id=str(row["order_id"]),
                courier=str(row["courier"]),
                awb=str(row["awb"]),
                remittance_ref=str(row["remittance_ref"]),
                collected_paise=to_paise(row["cod_collected"]),
                remitted_paise=to_paise(row["remitted_amount"]),
            )
        )

    return len(df)


def load_bank_transactions(session):
    df = pd.read_csv(DATA_DIR / "bank_statement.csv")

    for _, row in df.iterrows():
        session.add(
            BankTransaction(
                transaction_date=parse_order_datetime(row["date"]),
                narration=str(row["narration"]),
                credit_paise=to_paise(row["credit"]),
                debit_paise=to_paise(row["debit"]),
                balance_paise=to_paise(row["balance"]),
            )
        )

    return len(df)


def clear_imported_tables(session):
    """Clear imported source data before re-importing."""
    session.execute(delete(Payment))
    session.execute(delete(Settlement))
    session.execute(delete(Refund))
    session.execute(delete(Chargeback))
    session.execute(delete(CODRemittance))
    session.execute(delete(BankTransaction))
    session.execute(delete(Order))


def main():
    print("Starting CSV data import...")

    create_tables()
    session = SessionLocal()

    try:
        clear_imported_tables(session)

        summary = {
            "Orders": load_orders(session),
            "Payments": load_payments(session),
            "Settlements": load_settlements(session),
            "Refunds": load_refunds(session),
            "Chargebacks": load_chargebacks(session),
            "COD remittances": load_cod_remittances(session),
            "Bank transactions": load_bank_transactions(session),
        }

        session.commit()

        print("\nDATA IMPORT SUMMARY")

        for name, count in summary.items():
            print(f"{name}: {count}")

        print(f"\nTotal imported records: {sum(summary.values())}")
        print("CSV import completed successfully.")

    except Exception as error:
        session.rollback()
        print(f"\nDATA IMPORT FAILED: {error}")
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()
