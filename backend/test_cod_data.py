import pandas as pd
from backend.services.payment_matcher import DATA_DIR


def main():
    cod = pd.read_csv(DATA_DIR / "cod_remittances.csv")
    orders = pd.read_csv(DATA_DIR / "store_orders.csv")

    print("\nCOD REMITTANCES")
    print(cod.head().to_string(index=False))

    print("\nCOD columns:")
    print(cod.columns.tolist())

    print("\nSTORE ORDERS - COD")
    print(
        orders[
            orders["payment_method"].str.lower() == "cod"
        ].head().to_string(index=False)
    )

    print("\nOrder columns:")
    print(orders.columns.tolist())


if __name__ == "__main__":
    main()