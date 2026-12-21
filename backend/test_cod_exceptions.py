
from datetime import date

from backend.services.cod_matcher import (
    match_cod_orders_with_remittances,
    build_cod_exceptions,
)


def main():
    matched = match_cod_orders_with_remittances()

    exceptions = build_cod_exceptions(
        matched,
        as_of_date=date(2026, 12, 9),
    )

    print("\nCOD EXCEPTION SUMMARY")
    print(exceptions["issue_type"].value_counts())

    print("\nTOTAL EXCEPTIONS:", len(exceptions))

    print("\nEXCEPTION AMOUNTS")
    print(
        exceptions.groupby("issue_type")["amount_paise"]
        .agg(["count", "sum"])
    )

    print("\nTOTAL EXCEPTION AMOUNT (RUPEES):")
    print(exceptions["amount_paise"].sum() / 100)

    print("\nEXCEPTION RECORDS")
    print(exceptions.to_string(index=False))


if __name__ == "__main__":
    main()
