from backend.services.bank_matcher import (
    build_settlement_exceptions,
    reconcile_settlement_batches,
)


def main():
    reconciliation = reconcile_settlement_batches()

    print("\nSETTLEMENT RECONCILIATION STATUS")
    print(reconciliation["reconciliation_status"].value_counts())

    exceptions = build_settlement_exceptions()

    print("\nGENERATED SETTLEMENT EXCEPTIONS")
    print(exceptions.to_string(index=False))

    print("\nTOTAL EXCEPTIONS:", len(exceptions))

    print(
        "\nTOTAL AMOUNT (RUPEES):",
        exceptions["amount_paise"].sum() / 100,
    )


if __name__ == "__main__":
    main()