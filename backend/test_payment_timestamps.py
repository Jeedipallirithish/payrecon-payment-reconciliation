from backend.services.payment_matcher import load_all_payments


def main():
    payments = load_all_payments()

    print("\nPAYMENT DATA WITH STANDARDIZED TIMESTAMPS")

    print(
        payments[
            [
                "order_id",
                "gateway",
                "payment_id",
                "status",
                "payment_time",
            ]
        ].head(10).to_string(index=False)
    )

    print("\nMISSING PAYMENT TIMESTAMPS:")
    print(payments["payment_time"].isna().sum())


if __name__ == "__main__":
    main()