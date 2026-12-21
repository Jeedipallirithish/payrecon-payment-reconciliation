
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Payment

router = APIRouter(
    prefix="/api/payments",
    tags=["Payments"],
)


@router.get("/summary")
def payment_summary(db: Session = Depends(get_db)):
    total = db.scalar(
        select(func.count()).select_from(Payment)
    ) or 0

    total_amount = db.scalar(
        select(func.coalesce(func.sum(Payment.amount_paise), 0))
    ) or 0

    gateway_results = db.execute(
        select(
            Payment.gateway,
            func.count(Payment.payment_id),
            func.sum(Payment.amount_paise),
        ).group_by(Payment.gateway)
    ).all()

    status_results = db.execute(
        select(
            Payment.status,
            func.count(Payment.payment_id),
        ).group_by(Payment.status)
    ).all()

    return {
        "total_payments": total,
        "total_amount_paise": total_amount,
        "total_amount_rupees": total_amount / 100,
        "gateway_summary": [
            {
                "gateway": row[0],
                "count": row[1],
                "amount_paise": row[2] or 0,
                "amount_rupees": (row[2] or 0) / 100,
            }
            for row in gateway_results
        ],
        "status_summary": [
            {
                "status": row[0],
                "count": row[1],
            }
            for row in status_results
        ],
    }


@router.get("")
def get_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    gateway: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
):
    query = select(Payment)

    if gateway:
        query = query.where(Payment.gateway == gateway)

    if status:
        query = query.where(Payment.status == status)

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    ) or 0

    payments = db.scalars(
        query.order_by(Payment.payment_time.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "payments": [
            {
                "payment_id": p.payment_id,
                "order_id": p.order_id,
                "gateway": p.gateway,
                "status": p.status,
                "amount_paise": p.amount_paise,
                "amount_rupees": p.amount_paise / 100,
                "payment_time": p.payment_time,
            }
            for p in payments
        ],
    }


@router.get("/{payment_id}")
def get_payment(
    payment_id: str,
    db: Session = Depends(get_db),
):
    payment = db.get(Payment, payment_id)

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found",
        )

    return {
        "payment_id": payment.payment_id,
        "order_id": payment.order_id,
        "gateway": payment.gateway,
        "status": payment.status,
        "amount_paise": payment.amount_paise,
        "amount_rupees": payment.amount_paise / 100,
        "payment_time": payment.payment_time,
    }
