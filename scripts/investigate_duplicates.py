from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load datasets
orders = pd.read_csv(DATA_DIR / "store_orders.csv")
razorpay = pd.read_csv(DATA_DIR / "razorpay_payments.csv")
cashfree = pd.read_csv(DATA_DIR / "cashfree_payments.csv")
refunds = pd.read_csv(DATA_DIR / "refunds.csv")
rp_settlements = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
cf_settlements = pd.read_csv(DATA_DIR / "cashfree_settlements.csv")

# Standardize Razorpay payment records
rp = razorpay[
    ["order_receipt", "id", "status", "amount"]
].copy()

rp.columns = ["order_id", "payment_id", "payment_status", "amount_paise"]
rp["gateway"] = "razorpay"
rp["payment_status"] = rp["payment_status"].str.upper()

# Standardize Cashfree payment records
cf = cashfree[
    ["order_id", "cf_payment_id", "payment_status", "payment_amount"]
].copy()

cf.columns = ["order_id", "payment_id", "payment_status", "amount_rupees"]
cf["gateway"] = "cashfree"
cf["payment_status"] = cf["payment_status"].str.upper()

# Convert Cashfree rupees to integer paise
cf["amount_paise"] = (cf["amount_rupees"] * 100).round().astype("int64")

# Combine gateway payments
payments = pd.concat(
    [
        rp[["order_id", "payment_id", "payment_status", "gateway", "amount_paise"]],
        cf[["order_id", "payment_id", "payment_status", "gateway", "amount_paise"]]
    ],
    ignore_index=True
)

# Find successful payments belonging to the correct gateway
prepaid = orders[orders["payment_method"] == "prepaid"].copy()
prepaid["gateway"] = prepaid["gateway"].str.lower()

matched = prepaid.merge(
    payments,
    on=["order_id", "gateway"],
    how="left"
)

successful = matched[
    matched["payment_status"].isin(["CAPTURED", "SUCCESS"])
].copy()

# Identify orders with more than one successful payment ID
duplicate_orders = (
    successful.groupby("order_id")["payment_id"]
    .nunique()
)

duplicate_orders = duplicate_orders[duplicate_orders > 1].index

# Build settlement lookup tables
rp_paid_ids = set(
    rp_settlements.loc[
        rp_settlements["type"].str.lower() == "payment",
        "entity_id"
    ].astype(str)
)

cf_paid_ids = set(
    cf_settlements.loc[
        cf_settlements["transfer_type"].str.upper() == "PAYMENT",
        "reference_id"
    ].astype(str)
)

# Prepare refund lookup
refund_lookup = refunds.copy()
refund_lookup["payment_id"] = refund_lookup["payment_id"].astype(str)

# Inspect each potential duplicate order
for order_id in duplicate_orders:

    order = prepaid[prepaid["order_id"] == order_id].iloc[0]

    print("\n" + "=" * 65)
    print(f"ORDER: {order_id}")
    print(f"Store amount: ₹{order['total']:.2f}")
    print(f"Gateway: {order['gateway']}")
    print("=" * 65)

    order_payments = successful[
        successful["order_id"] == order_id
    ]

    for _, payment in order_payments.iterrows():

        payment_id = str(payment["payment_id"])
        amount = int(payment["amount_paise"])

        print(f"\nPayment ID: {payment_id}")
        print(f"Payment amount: ₹{amount / 100:.2f}")
        print(f"Included in settlement: "
              f"{payment_id in (rp_paid_ids if payment['gateway'] == 'razorpay' else cf_paid_ids)}")

        payment_refunds = refund_lookup[
            refund_lookup["payment_id"] == payment_id
        ]

        if payment_refunds.empty:
            print("Refund records: None")
        else:
            print("Refund records:")
            print(
                payment_refunds[
                    ["refund_id", "amount", "status"]
                ].to_string(index=False)
            )

# Investigate PG101533 separately
print("\n\n--- INVESTIGATE PG101533 ACROSS BOTH GATEWAYS ---")

print(
    payments[payments["order_id"] == "PG101533"][
        ["order_id", "gateway", "payment_id", "payment_status", "amount_paise"]
    ].to_string(index=False)
)