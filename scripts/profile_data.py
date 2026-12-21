from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def load_csv(filename):
    return pd.read_csv(DATA_DIR / filename)


# 1. Store order analysis
orders = load_csv("store_orders.csv")

print("\n--- ORDER PAYMENT METHODS ---")
print(orders["payment_method"].value_counts(dropna=False))

print("\n--- STORE FINANCIAL STATUS ---")
print(orders["financial_status"].value_counts(dropna=False))


# 2. Gateway payment analysis
razorpay = load_csv("razorpay_payments.csv")
cashfree = load_csv("cashfree_payments.csv")

print("\n--- RAZORPAY PAYMENT STATUS ---")
print(razorpay["status"].value_counts())

print("\n--- CASHFREE PAYMENT STATUS ---")
print(cashfree["payment_status"].value_counts())


# 3. Refund analysis
refunds = load_csv("refunds.csv")

print("\n--- REFUND STATUS ---")
print(refunds["status"].value_counts())


# 4. Chargeback analysis
chargebacks = load_csv("chargebacks.csv")

print("\n--- CHARGEBACK STATUS ---")
print(chargebacks["status"].value_counts())


# 5. Settlement batch analysis
razorpay_settlements = load_csv("razorpay_settlements.csv")
cashfree_settlements = load_csv("cashfree_settlements.csv")

print("\n--- RAZORPAY SETTLEMENT TYPES ---")
print(razorpay_settlements["type"].value_counts())

print("\nRazorpay unique settlement batches:")
print(razorpay_settlements["settlement_id"].nunique())

print("\n--- CASHFREE SETTLEMENT TYPES ---")
print(cashfree_settlements["transfer_type"].value_counts())

print("\nCashfree unique settlement batches:")
print(cashfree_settlements["settlement_id"].nunique())


# 6. COD analysis
cod = load_csv("cod_remittances.csv")

print("\n--- COD COURIER COUNTS ---")
print(cod["courier"].value_counts())