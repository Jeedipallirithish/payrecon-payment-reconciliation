import pandas as pd

from backend.services.payment_matcher import (
    load_all_payments,
    get_multiple_success_orders,
)

from backend.services.refund_matcher import load_refunds


def main():
    # Identify orders with multiple successful payment attempts.
    duplicates = get_multiple_success_orders()

    # Load all payment records.
    payments = load_all_payments()

    successful_payments = payments[
        payments["status"].isin(["captured", "success"])
    ].copy()

    # Keep successful payments belonging to duplicate orders.
    duplicate_payments = successful_payments.merge(
        duplicates[["order_id", "gateway"]],
        on=["order_id", "gateway"],
        how="inner",
    )

    # Load refunds and retain processed refunds.
    refunds = load_refunds()

    processed_refunds = refunds[
        refunds["status"] == "processed"
    ].copy()

    # Match each successful payment with its refund, if any.
    evidence = duplicate_payments.merge(
        processed_refunds[
            ["payment_id", "order_id", "gateway", "refund_id", "amount_paise"]
        ].rename(columns={
            "refund_id": "processed_refund_id",
            "amount_paise": "refund_amount_paise",
        }),
        on=["payment_id", "order_id", "gateway"],
        how="left",
    )

    evidence["refund_status"] = evidence[
        "processed_refund_id"
    ].notna().map({
        True: "PROCESSED_REFUND_FOUND",
        False: "NO_PROCESSED_REFUND",
    })

    print("\nDUPLICATE SUCCESSFUL PAYMENT EVIDENCE")

    print(
        evidence[
            [
                "order_id",
                "gateway",
                "payment_id",
                "amount_paise",
                "refund_status",
                "refund_amount_paise",
            ]
        ].to_string(index=False)
    )

    print("\nORDERS WITH MULTIPLE SUCCESSFUL PAYMENTS:", len(duplicates))
    print("SUCCESSFUL PAYMENT RECORDS:", len(evidence))


if __name__ == "__main__":
    main()