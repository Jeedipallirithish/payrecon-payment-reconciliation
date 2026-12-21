from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load datasets
orders = pd.read_csv(DATA_DIR / "store_orders.csv")
razorpay = pd.read_csv(DATA_DIR / "razorpay_payments.csv")
cashfree = pd.read_csv(DATA_DIR / "cashfree_payments.csv")

# Standardize gateway payment records
razorpay_payments = razorpay[
    ["order_receipt", "id", "status", "amount"]
].copy()

razorpay_payments.columns = [
    "order_id", "payment_id", "payment_status", "raw_amount"
]

razorpay_payments["gateway"] = "razorpay"
razorpay_payments["payment_status"] = (
    razorpay_payments["payment_status"].str.upper()
)

cashfree_payments = cashfree[
    ["order_id", "cf_payment_id", "payment_status", "payment_amount"]
].copy()

cashfree_payments.columns = [
    "order_id", "payment_id", "payment_status", "raw_amount"
]

cashfree_payments["gateway"] = "cashfree"
cashfree_payments["payment_status"] = (
    cashfree_payments["payment_status"].str.upper()
)

# Combine both gateway datasets
payments = pd.concat(
    [razorpay_payments, cashfree_payments],
    ignore_index=True
)

# Keep prepaid orders for this investigation
prepaid_orders = orders[
    orders["payment_method"] == "prepaid"
].copy()

# Find payment attempts associated with each order
matched = prepaid_orders.merge(
    payments,
    on="order_id",
    how="left"
)

# Summarize payment attempts per order
summary = matched.groupby("order_id").agg(
    payment_attempts=("payment_id", "count"),
    successful_attempts=(
        "payment_status",
        lambda x: (x == "CAPTURED").sum()
        + (x == "SUCCESS").sum()
    )
).reset_index()

# Identify orders requiring investigation
no_payment = summary[summary["payment_attempts"] == 0]

no_success = summary[
    (summary["payment_attempts"] > 0)
    & (summary["successful_attempts"] == 0)
]

multiple_attempts = summary[
    summary["payment_attempts"] > 1
]

print("\n--- PREPAID ORDER MATCHING SUMMARY ---")
print(f"Total prepaid orders: {len(prepaid_orders)}")
print(f"Orders with no gateway record: {len(no_payment)}")
print(f"Orders with attempts but no success: {len(no_success)}")
print(f"Orders with multiple payment attempts: {len(multiple_attempts)}")

print("\n--- EXAMPLES: NO PAYMENT RECORD ---")
print(no_payment.head(10).to_string(index=False))

print("\n--- EXAMPLES: NO SUCCESSFUL PAYMENT ---")
print(no_success.head(10).to_string(index=False))

print("\n--- EXAMPLES: MULTIPLE PAYMENT ATTEMPTS ---")
print(multiple_attempts.head(10).to_string(index=False))