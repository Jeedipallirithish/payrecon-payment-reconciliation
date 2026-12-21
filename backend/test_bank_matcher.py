
from backend.services.bank_matcher import load_bank_statement


def main():
    bank = load_bank_statement()

    print("\nBANK STATEMENT")
    print(bank.head(10).to_string(index=False))

    print("\nTotal bank transactions:", len(bank))

    print("\nTransactions with credit:")
    print(bank["credit_paise"].notna().sum())

    print("\nTransactions with debit:")
    print(bank["debit_paise"].notna().sum())

    print("\nMissing values:")
    print(bank.isnull().sum())

    print("\nTotal credit:")
    print(f"₹{bank['credit_paise'].sum() / 100:,.2f}")

    print("\nTotal debit:")
    print(f"₹{bank['debit_paise'].sum() / 100:,.2f}")


if __name__ == "__main__":
    main()
