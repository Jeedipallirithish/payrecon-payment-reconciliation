
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_razorpay_payments():
    """Load and standardize Razorpay payment records."""

    file_path = DATA_DIR / "razorpay_payments.csv"
    df = pd.read_csv(file_path, dtype={"id": str, "order_receipt": str})

    payments = pd.DataFrame({
        "payment_id": df["id"].astype(str),
        "order_id": df["order_receipt"].astype(str),
        "gateway": "razorpay",
        "status": df["status"].str.lower().str.strip(),
        "amount_paise": pd.to_numeric(df["amount"], errors="raise").astype("int64"),
        "payment_time": pd.to_datetime(
        df["created_at"],
        unit="s",
        utc=True
).dt    .tz_localize(None),
    })

    return payments


def load_cashfree_payments():
    """Load and standardize Cashfree payment records."""

    file_path = DATA_DIR / "cashfree_payments.csv"
    df = pd.read_csv(
        file_path,
        dtype={"cf_payment_id": str, "order_id": str}
    )

    payments = pd.DataFrame({
        "payment_id": df["cf_payment_id"].astype(str),
        "order_id": df["order_id"].astype(str),
        "gateway": "cashfree",
        "status": df["payment_status"].str.lower().str.strip(),
        "amount_paise": (
            pd.to_numeric(df["payment_amount"], errors="raise") * 100
        ).round().astype("int64"),
        "payment_time": pd.to_datetime(
    df["payment_time"],
    format="%d-%m-%Y %H:%M:%S",
    errors="raise"
),
    })

    return payments


def load_all_payments():
    """Combine standardized payment records from both gateways."""

    razorpay = load_razorpay_payments()
    cashfree = load_cashfree_payments()

    payments = pd.concat(
        [razorpay, cashfree],
        ignore_index=True
    )

    return payments



def match_payments_with_orders():
    """Match prepaid store orders with their gateway payment records."""

    orders_file = DATA_DIR / "store_orders.csv"

    orders = pd.read_csv(
        orders_file,
        dtype={"order_id": str}
    )

    # Keep only prepaid orders.
    prepaid_orders = orders[
        orders["payment_method"].str.lower().str.strip() == "prepaid"
    ].copy()

    # Normalize gateway names.
    prepaid_orders["gateway"] = (
        prepaid_orders["gateway"].str.lower().str.strip()
    )

    # Load standardized gateway payments.
    payments = load_all_payments()

    # Match using both order ID and gateway.
    matched = prepaid_orders.merge(
        payments,
        on=["order_id", "gateway"],
        how="left",
        suffixes=("_order", "_payment")
    )

    return matched


def summarize_payment_attempts():
    """Count successful and total payment attempts for each prepaid order."""

    matched = match_payments_with_orders()

    # Identify successful payment records.
    matched["is_successful"] = matched["status"].isin(
        ["captured", "success"]
    )

    # Group payment records by store order.
    summary = matched.groupby(
        ["order_id", "gateway"],
        as_index=False
    ).agg(
        total_attempts=("payment_id", "count"),
        successful_attempts=("is_successful", "sum")
    )

    # Classify each order based on successful payment count.
    summary["payment_result"] = "ONE_SUCCESS"

    summary.loc[
        summary["successful_attempts"] == 0,
        "payment_result"
    ] = "NO_SUCCESS"

    summary.loc[
        summary["successful_attempts"] > 1,
        "payment_result"
    ] = "MULTIPLE_SUCCESS"

    return summary



def get_multiple_success_orders():
    """Return orders with more than one successful payment."""

    summary = summarize_payment_attempts()

    duplicates = summary[
        summary["payment_result"] == "MULTIPLE_SUCCESS"
    ].copy()

    return duplicates

def build_duplicate_payment_exceptions():
    """
    Identify additional successful payments that have not been
    fully refunded.
    """

    from backend.services.refund_matcher import load_refunds

    payments = load_all_payments()

    # Keep only successful payments.
    successful = payments[
        payments["status"].isin(["captured", "success"])
    ].copy()

    # Sort payments chronologically within each order.
    successful = successful.sort_values(
        ["order_id", "gateway", "payment_time", "payment_id"]
    )

    # Load processed refunds.
    refunds = load_refunds()

    processed_refunds = refunds[
        refunds["status"] == "processed"
    ].copy()

    # Calculate total processed refund for each payment.
    refund_totals = (
        processed_refunds.groupby(
            ["payment_id", "order_id", "gateway"],
            as_index=False
        )
        .agg(refunded_paise=("amount_paise", "sum"))
    )

    # Attach refund totals to successful payments.
    successful = successful.merge(
        refund_totals,
        on=["payment_id", "order_id", "gateway"],
        how="left"
    )

    successful["refunded_paise"] = (
        successful["refunded_paise"].fillna(0).astype("int64")
    )

    exceptions = []

    # Examine each order's successful payments.
    for (order_id, gateway), group in successful.groupby(
        ["order_id", "gateway"]
    ):

        if len(group) <= 1:
            continue

        # The first successful payment is treated as the original.
        # Subsequent successful payments are potential duplicates.
        additional_payments = group.iloc[1:]

        for _, payment in additional_payments.iterrows():

            remaining_paise = (
                int(payment["amount_paise"])
                - int(payment["refunded_paise"])
            )

            # Only report a positive, unrefunded amount.
            if remaining_paise <= 0:
                continue

            exceptions.append({
                "issue_type": "DUPLICATE_PAYMENT_NO_REFUND",
                "order_id": order_id,
                "payment_id": payment["payment_id"],
                "amount_paise": remaining_paise,
                "explanation": (
                    "An additional successful payment was recorded "
                    "without a full processed refund in the available records."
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
        ]
    )