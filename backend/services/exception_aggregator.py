import pandas as pd

from backend.services.cod_matcher import (
    match_cod_orders_with_remittances,
    build_cod_exceptions,
)

from backend.services.payment_matcher import (
    build_duplicate_payment_exceptions,
)

from backend.services.bank_matcher import (
    build_settlement_exceptions,
)

from backend.services.refund_matcher import (
    build_failed_refund_exceptions,
)
DATA_CUTOFF_DATE = "2026-12-09"


def collect_cod_exceptions():
    """Collect COD reconciliation exceptions."""

    matched_cod = match_cod_orders_with_remittances()

    return build_cod_exceptions(
        matched_cod,
        as_of_date=DATA_CUTOFF_DATE,
    )


def collect_payment_exceptions():
    """Collect duplicate-payment exceptions."""

    return build_duplicate_payment_exceptions()


def collect_settlement_exceptions():
    """Collect settlement-to-bank exceptions."""

    return build_settlement_exceptions()




def collect_refund_exceptions():
    """Collect failed-refund exceptions."""

    return build_failed_refund_exceptions()

def collect_all_exceptions():
    """Combine all currently implemented exception categories."""

    cod_exceptions = collect_cod_exceptions()
    payment_exceptions = collect_payment_exceptions()
    settlement_exceptions = collect_settlement_exceptions()
    refund_exceptions = collect_refund_exceptions()

    all_exceptions = pd.concat(
        [
            cod_exceptions,
            payment_exceptions,
            settlement_exceptions,
            refund_exceptions,
        ],
        ignore_index=True,
    )

    return all_exceptions