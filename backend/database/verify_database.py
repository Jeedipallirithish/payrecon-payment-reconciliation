
from decimal import Decimal

from sqlalchemy import select, func

from backend.database.connection import SessionLocal
from backend.database.models import (
    Order,
    Payment,
    Settlement,
    Refund,
    Chargeback,
    CODRemittance,
    BankTransaction,
    WebhookEvent,
    PaymentState,
    ReconciliationException,
)

session = SessionLocal()

tables = [
    ("Orders", Order),
    ("Payments", Payment),
    ("Settlements", Settlement),
    ("Refunds", Refund),
    ("Chargebacks", Chargeback),
    ("COD remittances", CODRemittance),
    ("Bank transactions", BankTransaction),
    ("Webhook events", WebhookEvent),
    ("Payment states", PaymentState),
    ("Reconciliation exceptions", ReconciliationException),
]

try:
    print("\nFINAL DATABASE VERIFICATION")
    grand_total = 0

    for name, model in tables:
        count = session.scalar(
            select(func.count()).select_from(model)
        )
        grand_total += count
        print(f"{name}: {count}")

    exception_paise = session.scalar(
        select(
            func.coalesce(
                func.sum(ReconciliationException.amount_paise),
                0
            )
        )
    )

    print("\nTOTAL DATABASE RECORDS:", grand_total)
    print(
        "TOTAL EXCEPTION AMOUNT: ₹",
        f"{Decimal(exception_paise) / Decimal(100):,.2f}"
    )

    print("\nFINAL DATABASE VERIFICATION COMPLETED")

finally:
    session.close()
