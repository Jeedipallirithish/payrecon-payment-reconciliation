from backend.services.settlement_matcher import load_all_settlements


CUTOFF_LOST_PAYMENT_IDS = [
    "pay_vGJfgEJehwGWat",   # ₹499.00
    "pay_VGhdw7YVcG5SGG",   # ₹1,124.25
]


def main():
    settlements = load_all_settlements()

    print("\n========== SETTLEMENTS LINKED TO LOST CHARGEBACKS ==========")

    linked = settlements[
        settlements["reference_id"].astype(str).isin(
            CUTOFF_LOST_PAYMENT_IDS
        )
    ].copy()

    if linked.empty:
        print("No settlement rows directly reference these payment IDs.")
    else:
        print(
            linked[
                [
                    "gateway",
                    "settlement_id",
                    "transaction_type",
                    "reference_id",
                    "amount_paise",
                    "fee_paise",
                    "tax_paise",
                    "utr",
                    "settlement_date",
                ]
            ].to_string(index=False)
        )

    print("\n========== ALL SETTLEMENT ADJUSTMENTS ==========")

    adjustments = settlements[
        settlements["transaction_type"].astype(str).str.lower()
        == "adjustment"
    ]

    if adjustments.empty:
        print("No adjustment rows found.")
    else:
        print(
            adjustments[
                [
                    "gateway",
                    "settlement_id",
                    "transaction_type",
                    "reference_id",
                    "amount_paise",
                    "fee_paise",
                    "tax_paise",
                    "utr",
                    "settlement_date",
                ]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    main()