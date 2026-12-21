from backend.services.bank_matcher import reconcile_settlement_batches


TARGET_DISPUTES = [
    "disp_EFUpbNwich",
    "disp_6STEu3KH9q",
    "disp_XM2TMgwWuD",
]


def main():
    reconciliation = reconcile_settlement_batches()

    chargeback_batches = reconciliation[
        reconciliation["settlement_id"].astype(str).isin(
            [
                "setl_rkpnLbHHBvV7",
                "setl_S225bQknmpKK",
                "setl_tQWiDXTHdRGi",
            ]
        )
    ]

    print("\nCHARGEBACK ADJUSTMENT BANK RECONCILIATION")

    columns = [
        "gateway",
        "settlement_id",
        "utr",
        "net_amount_paise",
        "bank_amount_paise",
        "difference_paise",
        "reconciliation_status",
    ]

    print(chargeback_batches[columns].to_string(index=False))

    print("\nTOTAL ADJUSTMENT BATCHES:", len(chargeback_batches))


if __name__ == "__main__":
    main()