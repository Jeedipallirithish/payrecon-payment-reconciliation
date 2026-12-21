from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load data
orders = pd.read_csv(DATA_DIR / "store_orders.csv")
razorpay = pd.read_csv(DATA_DIR / "razorpay_payments.csv")
cashfree = pd.read_csv(DATA_DIR / "cashfree_payments.csv")

# Standardize Razorpay
rp = razorpay[
    ["order_receipt", "id", "status", "amount"]
].copy()

rp.columns = ["order_id", "payment_id", "payment_status", "amount"]
rp["gateway"] = "razorpay"
rp["payment_status"] = rp["payment_status"].str.upper()

# Standardize Cashfree
cf = cashfree[
    ["order_id", "cf_payment_id", "payment_status", "payment_amount"]
].copy()

cf.columns = ["order_id", "payment_id", "payment_status", "amount"]
cf["gateway"] = "cashfree"
cf["payment_status"] = cf["payment_status"].str.upper()

# Combine gateway records
payments = pd.concat([rp, cf], ignore_index=True)

# Prepare prepaid orders
prepaid = orders[
    orders["payment_method"] == "prepaid"
].copy()

prepaid["gateway"] = prepaid["gateway"].str.lower()

# Match using BOTH order ID and gateway
matched = prepaid.merge(
    payments,
    on=["order_id", "gateway"],
    how="left"
)

# Keep successful payment records only
successful = matched[
    matched["payment_status"].isin(["CAPTURED", "SUCCESS"])
].copy()

# Count successful payments per order
success_counts = successful.groupby("order_id").agg(
    successful_payment_count=("payment_id", "nunique"),
    payment_ids=("payment_id", lambda x: ", ".join(x.astype(str)))
).reset_index()

# Identify orders with multiple successful payments
possible_duplicates = success_counts[
    success_counts["successful_payment_count"] > 1
]

print("\n--- GATEWAY-AWARE MATCHING ---")
print(f"Prepaid orders: {len(prepaid)}")
print(f"Orders with successful payment: {successful['order_id'].nunique()}")
print(f"Orders with multiple successful payments: {len(possible_duplicates)}")

print("\n--- POSSIBLE DUPLICATE PAYMENT EXAMPLES ---")
print(possible_duplicates.head(15).to_string(index=False))

# Inspect one known order from the previous output
print("\n--- INVESTIGATE PG101533 ---")

print(
    prepaid[prepaid["order_id"] == "PG101533"][
        ["order_id", "total", "gateway", "financial_status"]
    ].to_string(index=False)
)

print(
    matched[matched["order_id"] == "PG101533"][
        ["order_id", "gateway", "payment_id", "payment_status", "amount"]
    ].to_string(index=False)
)