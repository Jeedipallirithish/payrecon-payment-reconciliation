
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import ReconciliationException

router = APIRouter(
    prefix="/api/exceptions",
    tags=["Exceptions"],
)


@router.get("/summary")
def exception_summary(db: Session = Depends(get_db)):
    total = db.scalar(
        select(func.count()).select_from(ReconciliationException)
    ) or 0

    total_paise = db.scalar(
        select(
            func.coalesce(
                func.sum(ReconciliationException.amount_paise),
                0
            )
        )
    ) or 0

    grouped = db.execute(
        select(
            ReconciliationException.issue_type,
            func.count(ReconciliationException.id),
            func.sum(ReconciliationException.amount_paise),
        )
        .group_by(ReconciliationException.issue_type)
        .order_by(ReconciliationException.issue_type)
    ).all()

    return {
        "total_exceptions": total,
        "total_amount_paise": total_paise,
        "total_amount_rupees": float(
            Decimal(total_paise) / Decimal(100)
        ),
        "by_issue_type": [
            {
                "issue_type": row[0],
                "count": row[1],
                "amount_paise": row[2] or 0,
                "amount_rupees": float(
                    Decimal(row[2] or 0) / Decimal(100)
                ),
            }
            for row in grouped
        ],
    }


@router.get("")
def get_exceptions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    issue_type: str | None = None,
    db: Session = Depends(get_db),
):
    query = select(ReconciliationException)

    if issue_type:
        query = query.where(
            ReconciliationException.issue_type == issue_type
        )

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    ) or 0

    records = db.scalars(
        query.order_by(ReconciliationException.id)
        .offset(skip)
        .limit(limit)
    ).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "exceptions": [
            {
                "id": item.id,
                "issue_type": item.issue_type,
                "order_id": item.order_id,
                "payment_id": item.payment_id,
                "amount_paise": item.amount_paise,
                "amount_rupees": item.amount_paise / 100,
                "explanation": item.explanation,
            }
            for item in records
        ],
    }


@router.get("/{exception_id}")
def get_exception(
    exception_id: int,
    db: Session = Depends(get_db),
):
    item = db.get(ReconciliationException, exception_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Exception not found",
        )

    return {
        "id": item.id,
        "issue_type": item.issue_type,
        "order_id": item.order_id,
        "payment_id": item.payment_id,
        "amount_paise": item.amount_paise,
        "amount_rupees": item.amount_paise / 100,
        "explanation": item.explanation,
    }
