
from backend.services.exception_aggregator import (
    collect_cod_exceptions,
)


def main():
    cod_exceptions = collect_cod_exceptions()

    print("\nCOD EXCEPTIONS FROM CENTRAL AGGREGATOR")
    print(cod_exceptions.to_string(index=False))

    print("\nTOTAL COD EXCEPTIONS:", len(cod_exceptions))

    print("\nEXCEPTION COUNTS")
    print(cod_exceptions["issue_type"].value_counts())

    print(
        "\nTOTAL AMOUNT (RUPEES):",
        cod_exceptions["amount_paise"].sum() / 100,
    )


if __name__ == "__main__":
    main()

