
from backend.services.bank_matcher import extract_bank_references


def main():
    bank = extract_bank_references()

    print("\nBANK REFERENCES")
    print(
        bank[
            ["narration", "utr", "remittance_ref", "credit_paise"]
        ].head(20).to_string(index=False)
    )

    print("\nTransactions with UTR:", bank["utr"].notna().sum())

    print(
        "Transactions with COD references:",
        bank["remittance_ref"].notna().sum()
    )

    print("\nUnique UTR references:", bank["utr"].nunique())

    print(
        "Unique COD references:",
        bank["remittance_ref"].nunique()
    )


if __name__ == "__main__":
    main()
