
from backend.services.cod_matcher import (
    load_cod_remittances,
    load_cod_orders,
    match_cod_orders_with_remittances,
)
from backend.services.cod_matcher import validate_cod_amounts

def main():
    cod = load_cod_remittances()
    orders = load_cod_orders()
    matched = match_cod_orders_with_remittances()

    print("\nCOD REMITTANCE LOADER")
    print("Total remittance records:", len(cod))
    print("Unique COD orders:", cod["order_id"].nunique())

    print("\nCOD ORDER LOADER")
    print("Total COD orders:", len(orders))

    print("\nCOD MATCHING")
    print("Total matched rows:", len(matched))

    print("\nRemittance status:")
    print(
        matched["remittance_match_status"]
        .value_counts(dropna=False)
    )

    print("\nSample matched records:")
    print(
        matched[
            [
                "order_id",
                "total",
                "order_total_paise",
                "courier",
                "awb",
                "cod_collected_paise",
                "remitted_amount_paise",
                "remittance_ref",
                "remittance_match_status",
            ]
        ].head(10).to_string(index=False)
    )
    validated = validate_cod_amounts(matched)

    print("\nCOLLECTION AMOUNT VALIDATION")
    print(validated["collection_status"].value_counts())

    print("\nREMITTANCE AMOUNT VALIDATION")
    print(validated["remittance_amount_status"].value_counts())

    print("\nCOLLECTION MISMATCHES")
    print(
        validated[
            validated["collection_status"] == "AMOUNT_MISMATCH"
        ][
            [
                "order_id",
                "order_total_paise",
                "cod_collected_paise",
                "remitted_amount_paise",
            ]
        ].to_string(index=False)
    )

    print("\nREMITTANCE MISMATCHES")
    print(
        validated[
            validated["remittance_amount_status"] == "AMOUNT_MISMATCH"
        ][
            [
                "order_id",
                "cod_collected_paise",
                "remitted_amount_paise",
            ]
        ].to_string(index=False)
    )

if __name__ == "__main__":
    main()
