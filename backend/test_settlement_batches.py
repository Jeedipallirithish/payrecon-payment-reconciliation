
from backend.services.settlement_matcher import calculate_settlement_batches


def main():
    batches = calculate_settlement_batches()

    print("\nSETTLEMENT BATCH SUMMARY")
    print(batches.head(10).to_string(index=False))

    print("\nTotal batches:", len(batches))

    print("\nBatches by gateway:")
    print(batches["gateway"].value_counts())

    print("\nTotal net settlement:")
    print(
        f"₹{batches['net_amount_paise'].sum() / 100:,.2f}"
    )

    print("\nMissing values:")
    print(batches.isnull().sum())


if __name__ == "__main__":
    main()
