
from backend.services.payment_matcher import (
    load_razorpay_payments,
    load_cashfree_payments,
    load_all_payments,
)


def main():
    razorpay = load_razorpay_payments()
    cashfree = load_cashfree_payments()
    all_payments = load_all_payments()

    print("\nRAZORPAY")
    print(razorpay.head())
    print("Rows:", len(razorpay))

    print("\nCASHFREE")
    print(cashfree.head())
    print("Rows:", len(cashfree))

    print("\nCOMBINED PAYMENTS")
    print(all_payments.head())
    print("Total rows:", len(all_payments))

    print("\nGateway distribution:")
    print(all_payments["gateway"].value_counts())

    print("\nStatus distribution:")
    print(all_payments["status"].value_counts())

    print("\nMissing values:")
    print(all_payments.isnull().sum())


if __name__ == "__main__":
    main()
