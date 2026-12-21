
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
    ReconciliationException,
)

router = APIRouter(
    prefix="/api/reconciliation",
    tags=["Reconciliation"],
)


def count_records(db, model):
    return db.scalar(
        select(func.count()).select_from(model)
    ) or 0


def sum_amount(db, model, column):
    return db.scalar(
        select(func.coalesce(func.sum(column), 0))
    ) or 0


@router.get("/summary")
def reconciliation_summary(db: Session = Depends(get_db)):
    exception_count = count_records(
        db, ReconciliationException
    )

    exception_paise = sum_amount(
        db,
        ReconciliationException,
        ReconciliationException.amount_paise,
    )

    return {
        "status": "success",
        "reconciliation_data": {
            "total_orders": count_records(db, Order),
            "total_payments": count_records(db, Payment),
            "total_settlements": count_records(db, Settlement),
            "total_refunds": count_records(db, Refund),
            "total_chargebacks": count_records(db, Chargeback),
            "total_cod_remittances": count_records(
                db, CODRemittance
            ),
            "total_bank_transactions": count_records(
                db, BankTransaction
            ),
        },
        "exceptions": {
            "count": exception_count,
            "amount_paise": exception_paise,
            "amount_rupees": float(
                Decimal(exception_paise) / Decimal(100)
            ),
        },
        "note": (
            "Exception amounts represent flagged reconciliation "
            "items, not necessarily confirmed financial losses."
        ),
    }

