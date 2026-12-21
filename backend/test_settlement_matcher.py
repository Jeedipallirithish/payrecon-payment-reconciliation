
from backend.services.settlement_matcher import (
    load_razorpay_settlements,
    load_cashfree_settlements,
    load_all_settlements,
)


def main():

    # Test Razorpay
    razorpay = load_razorpay_settlements()

    print("\nRAZORPAY SETTLEMENT RECORDS")
    print(razorpay.head(10))
    print("Total records:", len(razorpay))
    print("Settlement types:")
    print(razorpay["transaction_type"].value_counts())
    print("Unique batches:", razorpay["settlement_id"].nunique())
    print("Missing values:")
    print(razorpay.isnull().sum())

    # Test Cashfree
    cashfree = load_cashfree_settlements()

    print("\nCASHFREE SETTLEMENT RECORDS")
    print(cashfree.head(10))
    print("Total records:", len(cashfree))
    print("Settlement types:")
    print(cashfree["transaction_type"].value_counts())
    print("Unique batches:", cashfree["settlement_id"].nunique())
    print("Missing values:")
    print(cashfree.isnull().sum())

    all_settlements = load_all_settlements()

    print("\nCOMBINED SETTLEMENT RECORDS")
    print(all_settlements.head(10))

    print("\nTotal records:", len(all_settlements))

    print("\nGateway distribution:")
    print(all_settlements["gateway"].value_counts())

    print("\nTransaction type distribution:")
    print(all_settlements["transaction_type"].value_counts())

    print("\nUnique settlement batches by gateway:")
    print(
        all_settlements.groupby("gateway")["settlement_id"].nunique()
    )


if __name__ == "__main__":
    main()
