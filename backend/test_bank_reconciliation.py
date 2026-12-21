
from backend.services.bank_matcher import reconcile_settlement_batches


def main():
    matched = reconcile_settlement_batches()

    print("\nSETTLEMENT VS BANK RECONCILIATION")

    print(
        matched[
            [
                "gateway",
                "settlement_id",
                "utr",
                "net_amount_paise",
                "bank_amount_paise",
                "reconciliation_status"
            ]
        ].to_string(index=False)
    )

    print("\nReconciliation status:")
    print(matched["reconciliation_status"].value_counts())

    print("\nTotal settlement batches:", len(matched))

    print("\nMissing bank transfers:")
    print(
        matched[
            matched["reconciliation_status"] == "MISSING_IN_BANK"
        ][["gateway", "settlement_id", "utr", "net_amount_paise"]]
    )

    print("\nAmount mismatches:")
    print(
        matched[
            matched["reconciliation_status"] == "AMOUNT_MISMATCH"
        ][
            [
                "gateway",
                "settlement_id",
                "utr",
                "net_amount_paise",
                "bank_amount_paise"
            ]
        ]
    )
    print(
        matched[
            [
                "gateway",
                "settlement_id",
                "utr",
                "net_amount_paise",
                "bank_amount_paise",
                "difference_paise",
                "reconciliation_status",
            ]
        ].to_string(index=False)
    )

if __name__ == "__main__":
    main()
