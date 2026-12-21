from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Load datasets
orders = pd.read_csv(DATA_DIR / "store_orders.csv")
rp_payments = pd.read_csv(DATA_DIR / "razorpay_payments.csv")
cf_payments = pd.read_csv(DATA_DIR / "cashfree_payments.csv")

rp_settlements = pd.read_csv(DATA_DIR / "razorpay_settlements.csv")
cf_settlements = pd.read_csv(DATA_DIR / "cashfree_settlements.csv")

bank = pd.read_csv(DATA_DIR / "bank_statement.csv")

# Four orders requiring investigation
target_orders = [
    "PG100986",
    "PG101955",
    "PG102291",
    "PG103813"
]

for order_id in target_orders:

    order = orders[orders["order_id"] == order_id].iloc[0]
    gateway = order["gateway"].lower()

    print("\n" + "=" * 65)
    print(f"ORDER: {order_id}")
    print(f"Gateway: {gateway}")
    print(f"Store amount: ₹{order['total']:.2f}")
    print("=" * 65)

    # Find successful payments and their settlement rows
    if gateway == "razorpay":

        payments = rp_payments[
            (rp_payments["order_receipt"] == order_id)
            & (rp_payments["status"].str.lower() == "captured")
        ]

        settlements = rp_settlements
        reference_column = "entity_id"
        type_column = "type"
        utr_column = "utr"

    else:

        payments = cf_payments[
            (cf_payments["order_id"] == order_id)
            & (cf_payments["payment_status"].str.upper() == "SUCCESS")
        ]

        settlements = cf_settlements
        reference_column = "reference_id"
        type_column = "transfer_type"
        utr_column = "utr_no"

    for _, payment in payments.iterrows():

        payment_id = str(
            payment["id"] if gateway == "razorpay"
            else payment["cf_payment_id"]
        )

        print(f"\nPayment ID: {payment_id}")

        # Find payment settlement rows
        settlement_rows = settlements[
            (settlements[reference_column].astype(str) == payment_id)
            & (
                settlements[type_column].str.lower() == "payment"
                if gateway == "razorpay"
                else settlements[type_column].str.upper() == "PAYMENT"
            )
        ]

        if settlement_rows.empty:
            print("Settlement evidence: NOT FOUND")
            continue

        for _, settlement_row in settlement_rows.iterrows():

            settlement_id = settlement_row["settlement_id"]
            utr = str(settlement_row[utr_column])

            # Retrieve every row in this settlement batch
            batch = settlements[
                settlements["settlement_id"] == settlement_id
            ]

            if gateway == "razorpay":
                net_amount = (
                    batch["amount"] - batch["fee"] - batch["tax"]
                ).sum() / 100
            else:
                net_amount = (
                    batch["amount"]
                    - batch["service_charge"]
                    - batch["service_tax"]
                ).sum()

            # Match the batch UTR with the bank statement
            bank_match = bank[
                bank["narration"].astype(str).str.contains(
                    utr, regex=False, na=False
                )
            ]

            print(f"Settlement ID: {settlement_id}")
            print(f"UTR: {utr}")
            print(f"Batch net amount: ₹{net_amount:.2f}")

            if bank_match.empty:
                print("Bank evidence: NOT FOUND")
            else:
                bank_credit = bank_match["credit"].sum()

                print("Bank evidence: FOUND")
                print(f"Bank credit: ₹{bank_credit:.2f}")
                print(
                    f"Difference: ₹{abs(net_amount - bank_credit):.2f}"
                )