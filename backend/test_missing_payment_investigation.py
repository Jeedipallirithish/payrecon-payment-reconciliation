
import pandas as pd

from backend.services.payment_matcher import (
    match_payments_with_orders,
    load_all_payments,
)

from backend.services.settlement_matcher import (
    load_all_settlements,
)


def main():
    matched = match_payments_with_orders()

    # Orders without any gateway payment record
    missing = matched[
        matched["payment_id"].isna()
    ][["order_id", "gateway", "total"]].drop_duplicates()

    payments = load_all_payments()
    settlements = load_all_settlements()

    # Payment IDs already present in settlement records
    settlement_payment_ids = set(
        settlements.loc[
            settlements["transaction_type"] == "payment",
            "reference_id"
        ].astype(str)
    )

    # Gateway payment IDs
    gateway_payment_ids = set(
        payments["payment_id"].astype(str)
    )

    print("\nMISSING PAYMENT INVESTIGATION")

    results = []

    for _, order in missing.iterrows():
        order_id = order["order_id"]

        # Look for settlement references matching the order's payment records.
        # A direct order ID match is not assumed to be proof of payment.
        order_payments = payments[
            payments["order_id"] == order_id
        ]

        payment_ids = set(
            order_payments["payment_id"].astype(str)
        )

        matching_settlements = settlements[
            settlements["reference_id"].astype(str).isin(payment_ids)
        ]

        results.append({
            "order_id": order_id,
            "gateway": order["gateway"],
            "order_amount": order["total"],
            "gateway_records": len(order_payments),
            "settlement_records": len(matching_settlements),
        })

    result_df = pd.DataFrame(results)

    print(result_df.to_string(index=False))
    print("\nMissing payment orders:", len(result_df))

    print(
        "\nOrders with no gateway records:",
        (result_df["gateway_records"] == 0).sum()
    )

    print(
        "Orders with no matching settlement records:",
        (result_df["settlement_records"] == 0).sum()
    )


if __name__ == "__main__":
    main()
