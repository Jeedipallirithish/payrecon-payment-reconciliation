from backend.services.refund_matcher import load_refunds


FAILED_PAYMENT_IDS = [
    "9639052986",
    "pay_Fs9jQMFXLnCD7h",
    "pay_axwTPCmaB5UKm8",
    "pay_hJPJ8Va7zSTgHC",
]


def main():
    refunds = load_refunds()

    related_refunds = refunds[
        refunds["payment_id"].isin(FAILED_PAYMENT_IDS)
    ].copy()

    print("\nALL REFUNDS FOR FAILED-REFUND PAYMENT IDS")

    print(
        related_refunds[
            [
                "refund_id",
                "order_id",
                "payment_id",
                "status",
                "amount_paise",
            ]
        ].to_string(index=False)
    )

    print("\nREFUND STATUS COUNTS")
    print(related_refunds["status"].value_counts())


if __name__ == "__main__":
    main()