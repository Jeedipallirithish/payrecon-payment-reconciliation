
from backend.services.payment_matcher import summarize_payment_attempts


def main():
    summary = summarize_payment_attempts()

    print("\nPAYMENT ATTEMPT SUMMARY")
    print(summary.head(10))

    print("\nPayment result distribution:")
    print(summary["payment_result"].value_counts())

    print("\nOrders with multiple successful payments:")
    duplicates = summary[
        summary["payment_result"] == "MULTIPLE_SUCCESS"
    ]
    print(duplicates)

    print("\nTotal orders:", len(summary))


if __name__ == "__main__":
    main()
