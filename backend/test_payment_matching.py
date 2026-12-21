
from backend.services.payment_matcher import match_payments_with_orders


def main():
    matched = match_payments_with_orders()

    print("\nMATCHED PAYMENT DATA")
    print(matched.head(10))

    print("\nTotal matched rows:", len(matched))

    print("\nPrepaid orders:", matched["order_id"].nunique())

    print("\nOrders without payment records:")
    missing = matched[matched["payment_id"].isna()]
    print(missing[["order_id", "gateway", "total"]].head(10))
    print("Count:", missing["order_id"].nunique())

    print("\nPayment status distribution:")
    print(matched["status"].value_counts(dropna=False))


if __name__ == "__main__":
    main()
