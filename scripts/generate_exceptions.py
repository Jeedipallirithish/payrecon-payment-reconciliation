
from pathlib import Path
from decimal import Decimal

from backend.services.exception_aggregator import (
    collect_all_exceptions,
)


def main():
    # Generate all reconciliation exceptions
    exceptions = collect_all_exceptions()

    # Required output columns
    required_columns = [
        "issue_type",
        "order_id",
        "payment_id",
        "amount",
        "explanation",
    ]

    # Validate exception amounts
    if exceptions["amount_paise"].isna().any():
        raise ValueError("Missing exception amount found.")

    if (exceptions["amount_paise"] <= 0).any():
        raise ValueError("Exception amounts must be positive.")

    # Convert paise to rupees without float calculations
    exceptions["amount"] = exceptions["amount_paise"].apply(
        lambda value: format(
            Decimal(int(value)) / Decimal(100),
            ".2f",
        )
    )

    # Prepare exact challenge output format
    final_output = exceptions[required_columns].copy()

    # Create output directory
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "exceptions.csv"

    # Export CSV
    final_output.to_csv(output_file, index=False)

    print("FINAL EXCEPTIONS CSV GENERATED")
    print("File:", output_file)
    print("Total exceptions:", len(final_output))
    print("Total amount (INR):",
          sum(Decimal(value) for value in final_output["amount"]))

    print("\nException counts:")
    print(final_output["issue_type"].value_counts())

    print("\nOutput columns:")
    print(list(final_output.columns))


if __name__ == "__main__":
    main()
