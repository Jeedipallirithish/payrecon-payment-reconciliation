
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_bank_statement():
    """Load and standardize bank statement records."""

    file_path = DATA_DIR / "bank_statement.csv"

    df = pd.read_csv(file_path)

    bank = pd.DataFrame({
        "transaction_date": pd.to_datetime(
            df["date"],
            format="%d-%b-%Y",
            errors="raise"
        ),
        "narration": df["narration"].astype(str).str.strip(),
        "credit_paise": (
            pd.to_numeric(df["credit"], errors="coerce") * 100
        ).round().astype("Int64"),
        "debit_paise": (
            pd.to_numeric(df["debit"], errors="coerce") * 100
        ).round().astype("Int64"),
        "balance": pd.to_numeric(
            df["balance"], errors="raise"
        ),
    })

    return bank



def extract_bank_references():
    """Extract UTR and COD remittance references from bank narration."""

    bank = load_bank_statement()

    # Extract gateway settlement UTR references.
    bank["utr"] = bank["narration"].str.extract(
        r"(UTR[A-Za-z0-9]+)",
        expand=False
    )

    # Extract COD remittance references.
    bank["remittance_ref"] = bank["narration"].str.extract(
        r"IMPS/([A-Za-z0-9_-]+)",
        expand=False
    )

    return bank



from backend.services.settlement_matcher import calculate_settlement_batches


def reconcile_settlement_batches():
    """Compare gateway settlement batches with bank transactions."""

    batches = calculate_settlement_batches()
    bank = extract_bank_references()

    # Keep only bank transactions with a UTR.
    bank_utr = bank[bank["utr"].notna()].copy()

    # Calculate the signed bank transaction amount.
    bank_utr["bank_amount_paise"] = (
        bank_utr["credit_paise"].fillna(0)
        - bank_utr["debit_paise"].fillna(0)
    )

    # Group by UTR in case a reference appears in multiple bank rows.
    bank_by_utr = bank_utr.groupby(
        "utr",
        as_index=False
    ).agg(
        bank_amount_paise=("bank_amount_paise", "sum"),
        bank_transaction_count=("utr", "count")
    )

    # Match settlement batches with bank references.
    matched = batches.merge(
        bank_by_utr,
        on="utr",
        how="left",
        indicator=True
    )

    # Classify the reconciliation result.
    matched["reconciliation_status"] = "MISSING_IN_BANK"

    matched.loc[
        matched["_merge"] == "both",
        "reconciliation_status"
    ] = "AMOUNT_MISMATCH"

    matched.loc[
        matched["net_amount_paise"] == matched["bank_amount_paise"],
        "reconciliation_status"
    ] = "MATCHED"
    matched["difference_paise"] = (
        matched["net_amount_paise"]
        - matched["bank_amount_paise"]
    )
    return matched


def build_settlement_exceptions():
    """
    Build exceptions for settlement batches that do not
    reconcile with the bank statement.
    """

    matched = reconcile_settlement_batches()

    exceptions = []

    problem_batches = matched[
        matched["reconciliation_status"].isin(
            ["MISSING_IN_BANK", "AMOUNT_MISMATCH"]
        )
    ]

    for _, row in problem_batches.iterrows():

        status = row["reconciliation_status"]

        if status == "MISSING_IN_BANK":
            issue_type = "SETTLEMENT_NOT_FOUND_IN_BANK"

            amount_paise = abs(int(row["net_amount_paise"]))

            explanation = (
                f"Settlement batch {row['settlement_id']} has no "
                f"matching bank transaction for UTR {row['utr']}."
            )

        else:
            issue_type = "SETTLEMENT_AMOUNT_MISMATCH"

            amount_paise = abs(int(row["difference_paise"]))

            explanation = (
                f"Settlement batch {row['settlement_id']} differs "
                f"from the bank transaction by the reported amount."
            )

        if amount_paise <= 0:
            continue

        exceptions.append({
            "issue_type": issue_type,
            "order_id": "",
            "payment_id": "",
            "amount_paise": amount_paise,
            "explanation": explanation,
        })

    return pd.DataFrame(
        exceptions,
        columns=[
            "issue_type",
            "order_id",
            "payment_id",
            "amount_paise",
            "explanation",
        ],
    )