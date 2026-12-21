# PayRecon – Payment Reconciliation and Intelligence Platform

## 1. Project Overview

PayRecon is a payment reconciliation platform developed for the Pilgrim AI Intern Build Challenge.

The system brings together store orders, payment gateway transactions, settlements, refunds, chargebacks, COD remittances, bank statements and webhook events to identify reconciliation discrepancies.

It provides a centralized dashboard for monitoring payment operations, investigating exceptions and reviewing reconciliation results.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Backend API | FastAPI |
| Frontend Dashboard | Streamlit |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data Processing | Pandas, NumPy |
| HTTP Client | Requests, HTTPX |
| Webhook Security | HMAC-SHA256 |
| API Documentation | FastAPI Swagger UI |
| Version Control | Git |

## 3. System Architecture

The platform follows a modular architecture:

1. Data sources: Store orders, Razorpay, Cashfree, refunds, chargebacks, COD and bank statements.
2. Reconciliation services: Payment matching, settlement verification, refund matching, COD reconciliation and exception aggregation.
3. Database layer: SQLAlchemy and SQLite for structured records.
4. API layer: FastAPI endpoints for dashboard summaries, orders, payments, exceptions and reconciliation.
5. Webhook receiver: Secure event ingestion, signature verification and idempotency.
6. Frontend: Streamlit dashboard for operational monitoring and investigation.

## 4. Core Features

### Payment Reconciliation
- Combines Razorpay and Cashfree payment records.
- Matches gateway payments with store orders.
- Identifies multiple successful payment attempts.
- Investigates duplicate collections and refund evidence.

### Settlement and Bank Reconciliation
- Standardizes settlement records from both gateways.
- Calculates net settlement amounts.
- Matches settlement batches with bank statement transactions.
- Identifies settlement discrepancies and missing bank evidence.

### Refund Reconciliation
- Matches refund records with original gateway payments.
- Investigates processed and failed refunds.
- Checks settlement and bank evidence.

### COD Reconciliation
- Matches courier remittance records with COD orders.
- Compares collected and remitted amounts.
- Applies a 10-day remittance monitoring window.
- Identifies short and overdue remittances.

### Chargeback Investigation
- Matches chargeback records with gateway payments.
- Reviews settlement adjustments and bank evidence.
- Avoids double-counting adjustments already represented in settlement reconciliation.

### Secure Webhook Processing
- FastAPI webhook receiver.
- HMAC-SHA256 signature verification.
- Event ID-based idempotency.
- Duplicate event handling.
- Payment and refund event processing.
- Out-of-order event protection testing.

## 5. Database

The application uses SQLite with SQLAlchemy.

The database contains the following tables:

- orders
- payments
- settlements
- refunds
- chargebacks
- cod_remittances
- bank_transactions
- webhook_events
- payment_states
- reconciliation_exceptions

## 6. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Backend health |
| GET | /api/dashboard/summary | Dashboard metrics |
| GET | /api/orders | List orders |
| GET | /api/orders/{order_id} | Individual order |
| GET | /api/orders/{order_id}/payments | Linked payments |
| GET | /api/payments/summary | Payment summary |
| GET | /api/payments | Payment records |
| GET | /api/payments/{payment_id} | Individual payment |
| GET | /api/exceptions/summary | Exception summary |
| GET | /api/exceptions | Exception records |
| GET | /api/exceptions/{exception_id} | Individual exception |
| GET | /api/reconciliation/summary | Reconciliation summary |
| POST | /webhooks/payments | Webhook event receiver |

Swagger documentation is available at `/docs` when the FastAPI server is running.

## 7. Reconciliation Results

The current dataset produced the following results:

| Metric | Records |
|---|---:|
| Store Orders | 5,000 |
| Gateway Payments | 3,547 |
| Settlement Records | 3,403 |
| Refunds | 48 |
| Chargebacks | 6 |
| COD Remittances | 1,413 |
| Bank Transactions | 227 |
| Webhook Events | 3,619 |
| Reconciliation Exceptions | 25 |

**Total flagged exception amount: ₹99,608.28**

Exception categories:

- COD_REMITTANCE_OVERDUE
- COD_REMITTANCE_SHORT
- DUPLICATE_PAYMENT_NO_REFUND
- REFUND_FAILED
- SETTLEMENT_AMOUNT_MISMATCH
- SETTLEMENT_NOT_FOUND_IN_BANK

Flagged amounts are reconciliation findings requiring investigation and are not necessarily confirmed financial losses.

## 8. Streamlit Dashboard

The dashboard includes five navigation modules:

1. Executive Overview – Operational metrics, gateway performance and exception analysis.
2. Orders Management – Paginated order records and individual order search.
3. Payments Management – Gateway and payment status filters, payment search and CSV export.
4. Exception Monitoring – Exception summaries, issue filtering and CSV export.
5. Reconciliation – Consolidated reconciliation metrics.

## 9. Project Setup

### Requirements

- Windows 11
- Python 3.11
- Git
- Visual Studio Code

### Create and activate environment

```bash
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Start the backend API

```bash
uvicorn backend.main:app --reload --port 8080
```

### Start the Streamlit dashboard

Open another terminal with the virtual environment activated:

```bash
streamlit run streamlit_app.py
```

### Access the application

- Dashboard: http://localhost:8501
- API: http://127.0.0.1:8080
- API documentation: http://127.0.0.1:8080/docs

### Webhook receiver

The webhook receiver is a separate FastAPI service. Its startup command and webhook secret must be configured according to the implementation in `backend/webhook_receiver.py`.

## 10. Testing and Validation

The project includes validation scripts for:

- Payment matching
- Duplicate payment investigation
- Refund reconciliation
- Settlement verification
- Bank matching
- COD reconciliation
- Database table validation
- Webhook signature verification
- Webhook idempotency
- Out-of-order webhook event handling

The Streamlit dashboard and key API endpoints were manually tested during development.

## 11. Project Structure

```text
02-payment-reconciliation/
│
├── backend/
│   ├── api/
│   ├── database/
│   ├── services/
│   ├── main.py
│   └── webhook_receiver.py
│
├── data/
│   ├── README.md
│   └── webhook_emitter.py
│
├── output/              # Generated locally; excluded from Git
│
├── scripts/
│
├── streamlit_app.py
├── requirements.txt
├── Readme.md
├── brief.md
└── .gitignore
```

Original challenge datasets and generated database files are maintained locally and excluded from the Git repository.

## 12. Conclusion

PayRecon demonstrates an end-to-end payment reconciliation workflow combining data processing, financial matching, exception detection, secure webhook ingestion, database persistence, REST APIs and an interactive operational dashboard.

The system is designed to help identify discrepancies, support investigation and improve visibility into payment operations.