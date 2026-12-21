
import pandas as pd

from backend.services.payment_matcher import DATA_DIR


def load_cod_remittances():
    """
    Load and standardize courier COD remittance records.
    Monetary values are converted from rupees to integer paise.
    """

    cod = pd.read_csv(
        DATA_DIR / "cod_remittances.csv",
        dtype={
            "awb": str,
            "order_id": str,
            "remittance_ref": str,
        },
    )

    cod = cod.rename(
        columns={
            "cod_collected": "cod_collected_rupees",
            "remitted_amount": "remitted_amount_rupees",
        }
    )

    cod["cod_collected_paise"] = (
        (cod["cod_collected_rupees"] * 100)
        .round()
        .astype("int64")
    )

    cod["remitted_amount_paise"] = (
        (cod["remitted_amount_rupees"] * 100)
        .round()
        .astype("int64")
    )

    cod["remittance_date"] = pd.to_datetime(
        cod["remittance_date"],
        errors="coerce",
    )

    return cod


def load_cod_orders():
    """
    Load only COD orders from the store orders file.
    """

    orders = pd.read_csv(
        DATA_DIR / "store_orders.csv",
        dtype={"order_id": str},
    )

    orders = orders[
        orders["payment_method"].str.lower() == "cod"
    ].copy()

    orders["order_total_paise"] = (
        (orders["total"] * 100)
        .round()
        .astype("int64")
    )

    orders["delivered_at"] = pd.to_datetime(
        orders["delivered_at"],
        errors="coerce",
        utc=True,
    )

    return orders


def match_cod_orders_with_remittances():
    """
    Match COD store orders with courier remittance records using order_id.
    Keep all COD orders, including those without a remittance record.
    """

    orders = load_cod_orders()
    cod = load_cod_remittances()

    matched = orders.merge(
        cod,
        on="order_id",
        how="left",
        indicator=True,
    )

    matched["remittance_match_status"] = (
        matched["_merge"].map(
            {
                "both": "REMITTANCE_FOUND",
                "left_only": "REMITTANCE_NOT_FOUND",
            }
        )
    )

    return matched



def validate_cod_amounts(matched):
    """
    Compare store order totals, courier-collected amounts,
    and courier-remitted amounts using integer paise.
    """

    matched = matched.copy()

    matched["collection_status"] = "NOT_AVAILABLE"
    matched["remittance_amount_status"] = "NOT_AVAILABLE"

    has_remittance = matched["remittance_match_status"] == "REMITTANCE_FOUND"

    matched.loc[has_remittance, "collection_status"] = "MATCHED"
    matched.loc[has_remittance, "remittance_amount_status"] = "MATCHED"

    matched.loc[
        has_remittance
        & (
            matched["order_total_paise"]
            != matched["cod_collected_paise"]
        ),
        "collection_status",
    ] = "AMOUNT_MISMATCH"

    matched.loc[
        has_remittance
        & (
            matched["cod_collected_paise"]
            != matched["remitted_amount_paise"]
        ),
        "remittance_amount_status",
    ] = "AMOUNT_MISMATCH"

    return matched


def build_cod_exceptions(matched, as_of_date):
    """
    Build order-level COD exceptions.

    as_of_date should be a date representing the data cutoff.
    """

    from datetime import date
    import pandas as pd

    matched = validate_cod_amounts(matched).copy()

    if isinstance(as_of_date, str):
        as_of_date = date.fromisoformat(as_of_date)

    exceptions = []

    # 1. Short-remittance exceptions.
    short_rows = matched[
        matched["remittance_amount_status"] == "AMOUNT_MISMATCH"
    ]

    for _, row in short_rows.iterrows():
        difference_paise = (
            int(row["cod_collected_paise"])
            - int(row["remitted_amount_paise"])
        )

        exceptions.append({
            "issue_type": "COD_REMITTANCE_SHORT",
            "order_id": row["order_id"],
            "payment_id": "",
            "amount_paise": difference_paise,
            "explanation": (
                f"Courier collected more than it remitted for batch "
                f"{row['remittance_ref']}."
            ),
        })

    # 2. Overdue missing-remittance exceptions.
    missing = matched[
        matched["remittance_match_status"] == "REMITTANCE_NOT_FOUND"
    ].copy()

    missing["delivered_date_ist"] = (
        pd.to_datetime(missing["delivered_at"], utc=True)
        .dt.tz_convert("Asia/Kolkata")
        .dt.date
    )

    for _, row in missing.iterrows():
        delivered_date = row["delivered_date_ist"]

        if pd.isna(delivered_date):
            continue

        days_since_delivery = (as_of_date - delivered_date).days

        if days_since_delivery > 10:
            exceptions.append({
                "issue_type": "COD_REMITTANCE_OVERDUE",
                "order_id": row["order_id"],
                "payment_id": "",
                "amount_paise": int(row["order_total_paise"]),
                "explanation": (
                    "No courier remittance was recorded more than "
                    "10 days after delivery."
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
