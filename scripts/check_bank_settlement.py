from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load datasets
refunds = pd.read_csv(DATA_DIR / "refunds.csv")
rp_settlements = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
bank = pd.read_csv(DATA_DIR / "bank_statement.csv")

# Four orders with duplicate successful payments and refunds
duplicate_orders = [
    "PG100140",
    "PG101358",
    "PG103869",
    "PG104092"
]

# Get their refund IDs
relevant_refunds = refunds[
    refunds["order_id"].isin(duplicate_orders)
]

print("\n--- BANK VERIFICATION OF REFUND BATCHES ---")

for _, refund in relevant_refunds.iterrows():

    refund_id = str(refund["refund_id"])

    # Find the settlement row for this refund
    refund_row = rp_settlements[
        (rp_settlements["entity_id"].astype(str) == refund_id)
        & (rp_settlements["type"].str.lower() == "refund")
    ]

    if refund_row.empty:
        print(f"\nNo settlement found for {refund_id}")
        continue

    # Identify the batch and UTR
    settlement_id = refund_row.iloc[0]["settlement_id"]
    utr = str(refund_row.iloc[0]["utr"])

    # Get every row belonging to this batch
    batch = rp_settlements[
        rp_settlements["settlement_id"] == settlement_id
    ].copy()

    # Calculate complete batch net amount in paise
    batch_net_paise = (
        batch["amount"] - batch["fee"] - batch["tax"]
    ).sum()

    batch_net_rupees = batch_net_paise / 100

    # Find matching bank transaction by UTR
    bank_match = bank[
        bank["narration"].astype(str).str.contains(
            utr, regex=False, na=False
        )
    ]

    print("\n" + "=" * 60)
    print(f"Order ID: {refund['order_id']}")
    print(f"Refund ID: {refund_id}")
    print(f"Settlement batch: {settlement_id}")
    print(f"UTR: {utr}")
    print(f"Batch net amount: ₹{batch_net_rupees:.2f}")

    if bank_match.empty:
        print("Bank evidence: NOT FOUND")
    else:
        print("Bank evidence: FOUND")
        print(
            bank_match[
                ["date", "narration", "credit", "debit"]
            ].to_string(index=False)
        )

        bank_credit = bank_match["credit"].sum()

        print(f"Bank credit: ₹{bank_credit:.2f}")
        print(
            "Difference: "
            f"₹{abs(batch_net_rupees - bank_credit):.2f}"
        )