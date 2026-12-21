from backend.services.refund_matcher import (
    build_failed_refund_exceptions,
)


def main():
    exceptions = build_failed_refund_exceptions()

    print("\nFAILED REFUND EXCEPTIONS")

    print(exceptions.to_string(index=False))

    print("\nTOTAL EXCEPTIONS:", len(exceptions))

    print(
        "\nTOTAL AMOUNT (RUPEES):",
        exceptions["amount_paise"].sum() / 100,
    )


if __name__ == "__main__":
    main()