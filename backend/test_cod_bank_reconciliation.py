
import pandas as pd

from backend.services.cod_matcher import load_cod_remittances
from backend.services.bank_matcher import extract_bank_references


def main():
    cod = load_cod_remittances()
    bank = extract_bank_references()

    # Aggregate courier records by remittance batch.
    courier_batches = (
        cod.groupby("remittance_ref", as_index=False)
        .agg(
            courier=("courier", "first"),
            order_count=("order_id", "nunique"),
            collected_paise=("cod_collected_paise", "sum"),
            remitted_paise=("remitted_amount_paise", "sum"),
        )
    )

    # Aggregate bank transactions by the extracted reference.
    bank_batches = (
        bank.dropna(subset=["remittance_ref"])
        .assign(
            bank_amount_paise=lambda df: (
                df["credit_paise"].fillna(0)
                - df["debit_paise"].fillna(0)
            )
        )
        .groupby("remittance_ref", as_index=False)
        .agg(
            bank_amount_paise=("bank_amount_paise", "sum"),
            bank_transaction_count=("remittance_ref", "size"),
        )
    )

    result = courier_batches.merge(
        bank_batches,
        on="remittance_ref",
        how="left",
        indicator=True,
    )

    result["bank_amount_paise"] = (
        result["bank_amount_paise"].fillna(0).astype("int64")
    )

    result["bank_status"] = "MATCHED"

    result.loc[
        result["_merge"] == "left_only",
        "bank_status",
    ] = "MISSING_IN_BANK"

    result.loc[
        (result["_merge"] == "both")
        & (
            result["remitted_paise"]
            != result["bank_amount_paise"]
        ),
        "bank_status",
    ] = "AMOUNT_MISMATCH"

    result["difference_paise"] = (
        result["remitted_paise"] - result["bank_amount_paise"]
    )

    print("\nCOD BANK RECONCILIATION SUMMARY")
    print(result["bank_status"].value_counts())

    print("\nFOUR BATCHES WITH SHORT REMITTANCES")
    short_refs = [
        "BLU-REM-41502",
        "BLU-REM-70433",
        "DEL-REM-40037",
        "DEL-REM-91718",
    ]

    print(
        result[result["remittance_ref"].isin(short_refs)][
            [
                "courier",
                "remittance_ref",
                "order_count",
                "collected_paise",
                "remitted_paise",
                "bank_amount_paise",
                "difference_paise",
                "bank_status",
            ]
        ].to_string(index=False)
    )

    print("\nALL BANK MISMATCHES")
    print(
        result[result["bank_status"] != "MATCHED"][
            [
                "remittance_ref",
                "remitted_paise",
                "bank_amount_paise",
                "difference_paise",
                "bank_status",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
