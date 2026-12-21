from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load files
refunds = pd.read_csv(DATA_DIR / "refunds.csv")
rp_settlements = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
cf_settlements = pd.read_csv(DATA_DIR / "cashfree_settlements.csv")

# Load the eight potential duplicate orders
duplicate_orders = [
    "PG100140",
    "PG100986",
    "PG101358",
    "PG101955",
    "PG102291",
    "PG103813",
    "PG103869",
    "PG104092"
]

# Keep refunds belonging to these orders
relevant_refunds = refunds[
    refunds["order_id"].isin(duplicate_orders)
].copy()

print("\n--- REFUND SETTLEMENT INVESTIGATION ---")

for _, refund in relevant_refunds.iterrows():

    refund_id = str(refund["refund_id"])
    gateway = refund["gateway"].lower()

    print("\n" + "=" * 55)
    print(f"Order ID: {refund['order_id']}")
    print(f"Refund ID: {refund_id}")
    print(f"Gateway: {gateway}")
    print(f"Refund amount: ₹{refund['amount']:.2f}")
    print(f"Refund status: {refund['status']}")

    if gateway == "razorpay":

        settlement = rp_settlements[
            (rp_settlements["entity_id"].astype(str) == refund_id)
            & (rp_settlements["type"].str.lower() == "refund")
        ]

    else:

        settlement = cf_settlements[
            (cf_settlements["reference_id"].astype(str) == refund_id)
            & (cf_settlements["transfer_type"].str.upper() == "REFUND")
        ]

    if settlement.empty:
        print("Settlement evidence: NOT FOUND")
    else:
        print("Settlement evidence: FOUND")
        print(settlement.to_string(index=False))