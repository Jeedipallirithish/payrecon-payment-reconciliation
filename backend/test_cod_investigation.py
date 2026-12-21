
from backend.services.cod_matcher import (
    match_cod_orders_with_remittances,
    validate_cod_amounts,
)
from backend.services.bank_matcher import load_bank_statement


def main():
    matched = validate_cod_amounts(
        match_cod_orders_with_remittances()
    )

    bank = load_bank_statement()

    # Use the latest available date in the supplied data.
    cutoff = max(
        matched["remittance_date"].max().date(),
        bank["transaction_date"].max().date(),
    )

    print("DATASET CUTOFF:", cutoff)

    # 1. Investigate the five remittance amount mismatches.
    mismatches = matched[
        matched["remittance_amount_status"] == "AMOUNT_MISMATCH"
    ].copy()

    print("\nFIVE REMITTANCE MISMATCHES")
    print(
        mismatches[
            [
                "order_id",
                "courier",
                "cod_collected_paise",
                "remitted_amount_paise",
                "remittance_ref",
                "delivered_at",
                "remittance_date",
            ]
        ].to_string(index=False)
    )

    # Check whether other orders share those remittance references.
    refs = mismatches["remittance_ref"].dropna().unique()

    related = matched[matched["remittance_ref"].isin(refs)]

    print("\nALL ORDERS IN THE SAME REMITTANCE BATCHES")
    print(
        related[
            [
                "order_id",
                "courier",
                "cod_collected_paise",
                "remitted_amount_paise",
                "remittance_ref",
            ]
        ].sort_values("remittance_ref").to_string(index=False)
    )

    print("\nBATCH TOTALS FOR THESE REFERENCES")
    print(
        related.groupby(
            ["courier", "remittance_ref"],
            as_index=False,
        ).agg(
            order_count=("order_id", "nunique"),
            collected_paise=("cod_collected_paise", "sum"),
            remitted_paise=("remitted_amount_paise", "sum"),
        ).to_string(index=False)
    )

    # 2. Investigate the 173 orders without remittance records.
    missing = matched[
        matched["remittance_match_status"] == "REMITTANCE_NOT_FOUND"
    ].copy()

    # Convert UTC delivery timestamps to Indian local dates.
    missing["delivered_date_ist"] = (
        missing["delivered_at"]
        .dt.tz_convert("Asia/Kolkata")
        .dt.date
    )

    missing["days_since_delivery"] = (
        cutoff - missing["delivered_date_ist"]
    ).apply(lambda value: value.days if value is not None else None)

    missing["cod_remittance_status"] = "NOT_DELIVERED_OR_DATE_MISSING"

    delivered = missing["delivered_date_ist"].notna()

    missing.loc[
        delivered & (missing["days_since_delivery"] <= 10),
        "cod_remittance_status",
    ] = "WITHIN_10_DAY_WINDOW"

    missing.loc[
        delivered & (missing["days_since_delivery"] > 10),
        "cod_remittance_status",
    ] = "REMITTANCE_OVERDUE"

    print("\nMISSING REMITTANCE STATUS")
    print(missing["cod_remittance_status"].value_counts())

    print("\nMISSING REMITTANCE BREAKDOWN")
    print(
        missing[
            [
                "order_id",
                "delivery_status",
                "delivered_at",
                "delivered_date_ist",
                "days_since_delivery",
                "cod_remittance_status",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
