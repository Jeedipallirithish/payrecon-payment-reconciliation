
from backend.services.refund_matcher import load_refunds


def main():
    refunds = load_refunds()

    print("\nREFUND RECORDS")
    print(refunds.head(10))

    print("\nTotal refund records:", len(refunds))

    print("\nRefund status distribution:")
    print(refunds["status"].value_counts())

    print("\nRefund amount total:")
    print(f"₹{refunds['amount_paise'].sum() / 100:.2f}")

    print("\nMissing values:")
    print(refunds.isnull().sum())


if __name__ == "__main__":
    main()
