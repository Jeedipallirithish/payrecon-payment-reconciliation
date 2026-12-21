from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

PAYMENT_ID = "pay_B7qtMcKir5gZvh"

# Load Razorpay settlement and bank files
settlements = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
bank = pd.read_csv(DATA_DIR / "bank_statement.csv")

# Search for the webhook payment ID
payment_rows = settlements[
    (settlements["entity_id"].astype(str) == PAYMENT_ID)
    & (settlements["type"].str.lower() == "payment")
]

print("\n--- WEBHOOK PAYMENT SETTLEMENT CHECK ---")
print(f"Payment ID: {PAYMENT_ID}")

if payment_rows.empty:
    print("Settlement evidence: NOT FOUND")

else:
    print("Settlement evidence: FOUND")
    print("\nIndividual payment settlement row:")
    print(payment_rows.to_string(index=False))

    for _, row in payment_rows.iterrows():

        settlement_id = row["settlement_id"]
        utr = str(row["utr"])

        print(f"\nSettlement ID: {settlement_id}")
        print(f"UTR: {utr}")

        # Retrieve the complete batch
        batch = settlements[
            settlements["settlement_id"] == settlement_id
        ]

        batch_net = (
            batch["amount"] - batch["fee"] - batch["tax"]
        ).sum() / 100

        print(f"Batch net amount: ₹{batch_net:.2f}")

        # Find corresponding bank transfer
        bank_match = bank[
            bank["narration"].astype(str).str.contains(
                utr, regex=False, na=False
            )
        ]

        if bank_match.empty:
            print("Bank evidence: NOT FOUND")
        else:
            print("Bank evidence: FOUND")
            print(
                bank_match[
                    ["date", "narration", "credit"]
                ].to_string(index=False)
            )

            bank_credit = bank_match["credit"].sum()

            print(f"Bank credit: ₹{bank_credit:.2f}")
            print(f"Difference: ₹{abs(batch_net - bank_credit):.2f}")