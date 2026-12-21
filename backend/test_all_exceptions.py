from backend.services.exception_aggregator import (
    collect_all_exceptions,
)


def main():
    exceptions = collect_all_exceptions()

    print("\nALL RECONCILIATION EXCEPTIONS")

    print(exceptions.to_string(index=False))

    print("\nTOTAL EXCEPTIONS:", len(exceptions))

    print("\nEXCEPTION COUNTS:")
    print(exceptions["issue_type"].value_counts())

    print(
        "\nTOTAL EXCEPTION AMOUNT (RUPEES):",
        exceptions["amount_paise"].sum() / 100,
    )


if __name__ == "__main__":
    main()