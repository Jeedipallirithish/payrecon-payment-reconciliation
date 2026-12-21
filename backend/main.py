
from fastapi import FastAPI
from backend.api.orders import router as orders_router
from backend.api.dashboard import router as dashboard_router
from backend.api.payments import router as payments_router
from backend.api.exceptions import router as exceptions_router
from backend.api.reconciliation import router as reconciliation_router

app = FastAPI(
    title="Payment Reconciliation API",
    description="Payment and settlement reconciliation system",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Payment Reconciliation API is running",
        "status": "success",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "payment-reconciliation",
    }


app.include_router(dashboard_router)

app.include_router(orders_router)

app.include_router(payments_router)

app.include_router(exceptions_router)

app.include_router(reconciliation_router)