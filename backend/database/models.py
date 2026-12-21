
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    Text,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(
        String(50), primary_key=True
    )

    order_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    total_paise: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    financial_status: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class Payment(Base):
    __tablename__ = "payments"

    payment_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    order_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("orders.order_id"),
        nullable=False,
        index=True
    )

    gateway: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    amount_paise: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    payment_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class ReconciliationException(Base):
    __tablename__ = "reconciliation_exceptions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    issue_type: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )

    order_id: Mapped[str | None] = mapped_column(
        String(50), nullable=True, index=True
    )

    payment_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    amount_paise: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    explanation: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )


Index(
    "idx_payment_order_gateway",
    Payment.order_id,
    Payment.gateway
)



class Settlement(Base):
    __tablename__ = "settlements"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    gateway: Mapped[str] = mapped_column(String(30), nullable=False)
    settlement_id: Mapped[str] = mapped_column(String(100), nullable=False)
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)
    reference_id: Mapped[str] = mapped_column(String(100), nullable=False)

    amount_paise: Mapped[int] = mapped_column(Integer, nullable=False)
    fee_paise: Mapped[int] = mapped_column(Integer, default=0)
    tax_paise: Mapped[int] = mapped_column(Integer, default=0)

    utr: Mapped[str | None] = mapped_column(String(100), nullable=True)
    settlement_date: Mapped[str | None] = mapped_column(String(30), nullable=True)


class Refund(Base):
    __tablename__ = "refunds"

    refund_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    payment_id: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )

    order_id: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )

    gateway: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    amount_paise: Mapped[int] = mapped_column(Integer, nullable=False)


class Chargeback(Base):
    __tablename__ = "chargebacks"

    dispute_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    payment_id: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )

    gateway: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    amount_paise: Mapped[int] = mapped_column(Integer, nullable=False)
    opened_at: Mapped[str | None] = mapped_column(String(30), nullable=True)


class CODRemittance(Base):
    __tablename__ = "cod_remittances"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )

    courier: Mapped[str] = mapped_column(String(50), nullable=False)
    awb: Mapped[str] = mapped_column(String(100), nullable=False)
    remittance_ref: Mapped[str] = mapped_column(String(100), nullable=False)

    collected_paise: Mapped[int] = mapped_column(Integer, nullable=False)
    remitted_paise: Mapped[int] = mapped_column(Integer, nullable=False)


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    event_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[str] = mapped_column(String(50), nullable=False)
    received_at: Mapped[str] = mapped_column(String(50), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    body_hash: Mapped[str] = mapped_column(String(64), nullable=False)



class BankTransaction(Base):
    __tablename__ = "bank_transactions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    transaction_date: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    narration: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    credit_paise: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    debit_paise: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    balance_paise: Mapped[int] = mapped_column(
        Integer, nullable=False
    )



class PaymentState(Base):
    __tablename__ = "payment_states"

    payment_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )

    order_id: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )

    gateway: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    payment_status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    amount_paise: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    event_created_at: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    latest_event_id: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
