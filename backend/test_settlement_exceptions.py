from backend.services.settlement_matcher import load_all_settlements
from backend.services.bank_matcher import extract_bank_references


def main():
    settlements = load_all_settlements()
    bank = extract_bank_references()

    # Exception A: Cashfree amount mismatch
    print("\n========== CASHFREE MISMATCH ==========")

    cashfree_batch = settlements[
        (settlements["gateway"] == "cashfree")
        & (settlements["settlement_id"].astype(str) == "84124710")
    ].copy()

    print(
        cashfree_batch[
            [
                "settlement_id",
                "transaction_type",
                "reference_id",
                "amount_paise",
                "fee_paise",
                "tax_paise",
                "utr",
            ]
        ].to_string(index=False)
    )

    print("\nCashfree batch totals (rupees):")
    print("Transactions:", len(cashfree_batch))
    print("Gross:", cashfree_batch["amount_paise"].sum() / 100)
    print("Fees:", cashfree_batch["fee_paise"].sum() / 100)
    print("Tax:", cashfree_batch["tax_paise"].sum() / 100)
    print(
        "Net:",
        (
            cashfree_batch["amount_paise"].sum()
            - cashfree_batch["fee_paise"].sum()
            - cashfree_batch["tax_paise"].sum()
        ) / 100,
    )

    # Exception B: Razorpay batch missing from bank
    print("\n========== RAZORPAY MISSING BANK TRANSFER ==========")

    razorpay_batch = settlements[
        (settlements["gateway"] == "razorpay")
        & (
            settlements["settlement_id"].astype(str)
            == "setl_t7rhN3EfRde7"
        )
    ].copy()

    print(
        razorpay_batch[
            [
                "settlement_id",
                "transaction_type",
                "reference_id",
                "amount_paise",
                "fee_paise",
                "tax_paise",
                "utr",
            ]
        ].to_string(index=False)
    )

    print("\nBank rows containing the missing UTR:")
    missing_utr = "UTR231010945975"

    print(
        bank[bank["utr"] == missing_utr].to_string(index=False)
    )

    print("\nBank rows with the same expected amount:")
    expected_amount = 7972043

    print(
        bank[
            (bank["credit_paise"] == expected_amount)
            | (bank["debit_paise"] == expected_amount)
        ].to_string(index=False)
    )
    print("\n========== CASHFREE BANK ENTRY ==========")

    mismatch_utr = "UTR919520984634"

    print(
        bank[bank["utr"] == mismatch_utr][
            [
                "transaction_date",
                "narration",
                "credit_paise",
                "debit_paise",
                "utr",
            ]
        ].to_string(index=False)
    )

    print("\n========== RAZORPAY SETTLEMENT DATE ==========")

    print(
        razorpay_batch[
            ["settlement_date", "utr", "amount_paise", "fee_paise", "tax_paise"]
        ].to_string(index=False)
    )

if __name__ == "__main__":
    main()