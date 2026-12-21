
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_refunds():
    """Load and standardize refund records."""

    file_path = DATA_DIR / "refunds.csv"

    df = pd.read_csv(
        file_path,
        dtype={
            "refund_id": str,
            "order_id": str,
            "payment_id": str,
        }
    )

    refunds = pd.DataFrame({
        "refund_id": df["refund_id"].astype(str),
        "gateway": df["gateway"].str.lower().str.strip(),
        "order_id": df["order_id"].astype(str),
        "payment_id": df["payment_id"].astype(str),
        "status": df["status"].str.lower().str.strip(),
        "amount_paise": (
            pd.to_numeric(df["amount"], errors="raise") * 100
        ).round().astype("int64"),
    })

    return refunds




from backend.services.payment_matcher import load_all_payments



def match_refunds_with_payments():
    """Match refund records with their original gateway payments."""

    refunds = load_refunds()
    payments = load_all_payments()

    refunds = refunds.rename(columns={
        "amount_paise": "refund_amount_paise",
        "status": "refund_status"
    })

    payments = payments.rename(columns={
        "amount_paise": "payment_amount_paise",
        "status": "payment_status"
    })

    matched = refunds.merge(
        payments,
        on=["payment_id", "order_id", "gateway"],
        how="left",
        indicator=True
    )

    return matched
def build_failed_refund_exceptions():
    """
    Identify failed refunds that have no processed refund
    recorded for the same payment.
    """

    refunds = load_refunds()

    # Separate failed and successfully processed refunds.
    failed_refunds = refunds[
        refunds["status"] == "failed"
    ].copy()

    processed_refunds = refunds[
        refunds["status"] == "processed"
    ].copy()

    # Find payment IDs that have a processed refund.
    processed_payment_ids = set(
        processed_refunds["payment_id"]
    )

    exceptions = []

    for _, row in failed_refunds.iterrows():

        # Do not report a failed attempt if a processed refund
        # exists for the same payment.
        if row["payment_id"] in processed_payment_ids:
            continue

        amount_paise = int(row["amount_paise"])

        if amount_paise <= 0:
            continue

        exceptions.append({
            "issue_type": "REFUND_FAILED",
            "order_id": row["order_id"],
            "payment_id": row["payment_id"],
            "amount_paise": amount_paise,
            "explanation": (
                f"Refund {row['refund_id']} failed and no "
                "processed refund was found for this payment."
            ),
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