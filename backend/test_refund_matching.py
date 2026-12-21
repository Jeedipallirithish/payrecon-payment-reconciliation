
from backend.services.refund_matcher import match_refunds_with_payments


def main():
    matched = match_refunds_with_payments()

    print("\nREFUNDS MATCHED WITH PAYMENTS")

    print(
        matched[
            [
                "refund_id",
                "order_id",
                "payment_id",
                "refund_status",
                "payment_status",
                "refund_amount_paise",
                "payment_amount_paise",
                "_merge"
            ]
        ].head(10)
    )

    print("\nRefund matching distribution:")
    print(matched["_merge"].value_counts())

    print("\nRefund status distribution:")
    print(matched["refund_status"].value_counts())

    print("\nUnmatched refunds:")
    unmatched = matched[matched["_merge"] == "left_only"]

    print(
        unmatched[
            ["refund_id", "order_id", "payment_id", "refund_amount_paise"]
        ]
    )

    print("\nTotal refund records:", len(matched))
    print("\n========== FAILED REFUND INVESTIGATION ==========")

    failed_refunds = matched[
        matched["refund_status"] == "failed"
    ].copy()

    print(
        failed_refunds[
            [
                "refund_id",
                "order_id",
                "payment_id",
                "gateway",
                "refund_status",
                "refund_amount_paise",
                "payment_status",
                "payment_amount_paise",
                "_merge",
            ]
        ].to_string(index=False)
    )

    print("\nTOTAL FAILED REFUNDS:", len(failed_refunds))

    print(
        "\nTOTAL FAILED REFUND AMOUNT (RUPEES):",
        failed_refunds["refund_amount_paise"].sum() / 100,
    )

if __name__ == "__main__":
    main()
