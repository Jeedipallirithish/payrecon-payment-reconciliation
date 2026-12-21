from backend.services.payment_matcher import (
    build_duplicate_payment_exceptions,
)


def main():
    exceptions = build_duplicate_payment_exceptions()

    print("\nDUPLICATE PAYMENT EXCEPTIONS")

    if exceptions.empty:
        print("No duplicate payment exceptions found.")
        return

    print(exceptions.to_string(index=False))

    print("\nTOTAL EXCEPTIONS:", len(exceptions))

    print(
        "\nTOTAL AMOUNT (RUPEES):",
        exceptions["amount_paise"].sum() / 100
    )


if __name__ == "__main__":
    main()