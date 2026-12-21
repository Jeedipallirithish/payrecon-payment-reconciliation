
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.database.connection import get_db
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

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):

    def count_records(model):
        return db.scalar(
            select(func.count()).select_from(model)
        ) or 0

    exception_paise = db.scalar(
        select(
            func.coalesce(
                func.sum(ReconciliationException.amount_paise),
                0
            )
        )
    ) or 0

    return {
        "status": "success",
        "database_summary": {
            "orders": count_records(Order),
            "payments": count_records(Payment),
            "settlements": count_records(Settlement),
            "refunds": count_records(Refund),
            "chargebacks": count_records(Chargeback),
            "cod_remittances": count_records(CODRemittance),
            "bank_transactions": count_records(BankTransaction),
            "webhook_events": count_records(WebhookEvent),
            "payment_states": count_records(PaymentState),
            "reconciliation_exceptions": count_records(
                ReconciliationException
            ),
        },
        "exception_amount_rupees": float(
            Decimal(exception_paise) / Decimal(100)
        ),
    }
