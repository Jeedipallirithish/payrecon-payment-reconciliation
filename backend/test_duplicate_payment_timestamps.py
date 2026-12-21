import pandas as pd

from backend.services.payment_matcher import DATA_DIR

CANDIDATE_ORDERS = [
    "PG100986",
    "PG101955",
    "PG102291",
    "PG103813",
]


def main():
    razorpay = pd.read_csv(
        DATA_DIR / "razorpay_payments.csv",
        dtype={"id": str, "order_receipt": str},
    )

    cashfree = pd.read_csv(
        DATA_DIR / "cashfree_payments.csv",
        dtype={"cf_payment_id": str, "order_id": str},
    )

    print("\nRAZORPAY COLUMNS:")
    print(razorpay.columns.tolist())

    print("\nCASHFREE COLUMNS:")
    print(cashfree.columns.tolist())

    print("\nRAZORPAY CANDIDATE RECORDS:")
    print(
        razorpay[
            razorpay["order_receipt"].isin(CANDIDATE_ORDERS)
        ].to_string(index=False)
    )

    print("\nCASHFREE CANDIDATE RECORDS:")
    print(
        cashfree[
            cashfree["order_id"].isin(CANDIDATE_ORDERS)
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()