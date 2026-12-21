
from backend.services.payment_matcher import get_multiple_success_orders
from backend.services.refund_matcher import match_refunds_with_payments


def main():
    duplicates = get_multiple_success_orders()
    refunds = match_refunds_with_payments()

    duplicate_orders = duplicates[
        ["order_id", "gateway"]
    ]

    # Keep only refunds belonging to duplicate-payment orders.
    duplicate_refunds = duplicate_orders.merge(
        refunds,
        on=["order_id", "gateway"],
        how="left"
    )

    print("\nDUPLICATE PAYMENT ORDERS")
    print(duplicates)

    print("\nREFUNDS FOR DUPLICATE PAYMENT ORDERS")
    print(
        duplicate_refunds[
            [
                "order_id",
                "payment_id",
                "refund_id",
                "refund_status",
                "refund_amount_paise"
            ]
        ].to_string(index=False)
    )

    print("\nRefund status distribution:")
    print(duplicate_refunds["refund_status"].value_counts(dropna=False))


if __name__ == "__main__":
    main()
