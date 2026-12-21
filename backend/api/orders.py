
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Order, Payment

router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


@router.get("")
def get_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    total = db.scalar(
        select(func.count()).select_from(Order)
    ) or 0

    orders = db.scalars(
        select(Order)
        .order_by(Order.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    return {
        "status": "success",
        "total": total,
        "skip": skip,
        "limit": limit,
        "orders": [
            {
                "order_id": order.order_id,
                "order_type": order.order_type,
                "total_paise": order.total_paise,
                "total_rupees": order.total_paise / 100,
                "financial_status": order.financial_status,
                "created_at": order.created_at,
            }
            for order in orders
        ],
    }


@router.get("/{order_id}")
def get_order(
    order_id: str,
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    return {
        "order_id": order.order_id,
        "order_type": order.order_type,
        "total_paise": order.total_paise,
        "total_rupees": order.total_paise / 100,
        "financial_status": order.financial_status,
        "created_at": order.created_at,
    }


@router.get("/{order_id}/payments")
def get_order_payments(
    order_id: str,
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    payments = db.scalars(
        select(Payment).where(
            Payment.order_id == order_id
        )
    ).all()

    return {
        "order_id": order_id,
        "total_payments": len(payments),
        "payments": [
            {
                "payment_id": payment.payment_id,
                "gateway": payment.gateway,
                "status": payment.status,
                "amount_paise": payment.amount_paise,
                "amount_rupees": payment.amount_paise / 100,
                "payment_time": payment.payment_time,
            }
            for payment in payments
        ],
    }
