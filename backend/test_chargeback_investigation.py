import pandas as pd

from backend.services.payment_matcher import load_all_payments
from backend.services.refund_matcher import load_refunds


def main():
    chargebacks = pd.read_csv(
        "data/chargebacks.csv",
        dtype={"payment_id": str}
    )

    payments = load_all_payments()
    refunds = load_refunds()

    # Match chargebacks against gateway payments.
    payment_evidence = chargebacks.merge(
        payments,
        on=["payment_id", "gateway"],
        how="left",
        indicator=True,
        suffixes=("_dispute", "_payment"),
    )

    # Match chargebacks against refund records.
    refund_evidence = chargebacks.merge(
        refunds,
        on=["payment_id", "gateway"],
        how="left",
        suffixes=("_dispute", "_refund"),
    )

    print("\n========== CHARGEBACK PAYMENT MATCHING ==========")

    print(
        payment_evidence[
            [
                "dispute_id",
                "payment_id",
                "amount",
                "status_dispute",
                "opened_at",
                "status_payment",
                "amount_paise",
                "_merge",
            ]
        ].to_string(index=False)
    )

    print("\nPAYMENT MATCH COUNTS:")
    print(payment_evidence["_merge"].value_counts())

    print("\n========== CHARGEBACK REFUND MATCHING ==========")

    print(
        refund_evidence[
            [
                "dispute_id",
                "payment_id",
                "refund_id",
                "status_dispute",
                "status_refund",
                "amount_paise",
            ]
        ].to_string(index=False)
    )

    print("\n========== CHARGEBACK STATUS COUNTS ==========")
    print(chargebacks["status"].value_counts())

    print("\n========== DATE CHECK ==========")
    chargebacks["opened_at"] = pd.to_datetime(
        chargebacks["opened_at"]
    )

    print(
        chargebacks[
            ["dispute_id", "status", "opened_at"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()