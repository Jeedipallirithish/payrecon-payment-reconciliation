
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_razorpay_settlements():
    """Load and standardize Razorpay settlement records."""

    file_path = DATA_DIR / "razorpay_settlements.csv"

    df = pd.read_csv(
        file_path,
        dtype={
            "settlement_id": str,
            "entity_id": str,
            "utr": str,
        }
    )

    settlements = pd.DataFrame({
        "gateway": "razorpay",
        "settlement_id": df["settlement_id"],
        "transaction_type": df["type"].str.lower().str.strip(),
        "reference_id": df["entity_id"],
        "amount_paise": pd.to_numeric(
            df["amount"], errors="raise"
        ).astype("int64"),
        "fee_paise": pd.to_numeric(
            df["fee"], errors="raise"
        ).astype("int64"),
        "tax_paise": pd.to_numeric(
            df["tax"], errors="raise"
        ).astype("int64"),
        "settlement_date": pd.to_datetime(
            df["settled_on"], errors="raise"
        ),
        "utr": df["utr"],
    })

    return settlements




def load_cashfree_settlements():
    """Load and standardize Cashfree settlement records."""

    file_path = DATA_DIR / "cashfree_settlements.csv"

    df = pd.read_csv(
        file_path,
        dtype={
            "settlement_id": str,
            "reference_id": str,
            "utr_no": str,
        }
    )

    settlements = pd.DataFrame({
        "gateway": "cashfree",
        "settlement_id": df["settlement_id"],
        "transaction_type": (
            df["transfer_type"].str.lower().str.strip()
        ),
        "reference_id": df["reference_id"],
        "amount_paise": (
            pd.to_numeric(df["amount"], errors="raise") * 100
        ).round().astype("int64"),
        "fee_paise": (
            pd.to_numeric(df["service_charge"], errors="raise") * 100
        ).round().astype("int64"),
        "tax_paise": (
            pd.to_numeric(df["service_tax"], errors="raise") * 100
        ).round().astype("int64"),
        "settlement_date": pd.to_datetime(
            df["settlement_date"],
            format="%d/%m/%Y",
            errors="raise"
        ),
        "utr": df["utr_no"],
    })

    return settlements


def load_all_settlements():
    """Combine Razorpay and Cashfree settlement records."""

    razorpay = load_razorpay_settlements()
    cashfree = load_cashfree_settlements()

    settlements = pd.concat(
        [razorpay, cashfree],
        ignore_index=True
    )

    return settlements



def calculate_settlement_batches():
    """Calculate net settlement amount for each gateway batch."""

    settlements = load_all_settlements()

    settlements["net_amount_paise"] = (
        settlements["amount_paise"]
        - settlements["fee_paise"]
        - settlements["tax_paise"]
    )

    batches = settlements.groupby(
        ["gateway", "settlement_id", "utr", "settlement_date"],
        as_index=False
    ).agg(
        transaction_count=("reference_id", "count"),
        total_amount_paise=("amount_paise", "sum"),
        total_fee_paise=("fee_paise", "sum"),
        total_tax_paise=("tax_paise", "sum"),
        net_amount_paise=("net_amount_paise", "sum")
    )

    return batches
