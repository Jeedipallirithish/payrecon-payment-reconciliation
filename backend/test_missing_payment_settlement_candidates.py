
import json
from decimal import Decimal
from pathlib import Path

from backend.services.payment_matcher import (
    match_payments_with_orders,
)
from backend.services.settlement_matcher import (
    load_all_settlements,
)
from backend.services.bank_matcher import (
    reconcile_settlement_batches,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEBHOOK_FILE = PROJECT_ROOT / "data" / "webhook_events.jsonl"


def to_paise(amount):
    return int(Decimal(str(amount)) * 100)


def main():
    matched = match_payments_with_orders()

    missing_orders = (
        matched[matched["payment_id"].isna()]
        [["order_id", "gateway", "total"]]
        .drop_duplicates()
    )

    events = []

    with open(WEBHOOK_FILE, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            event = json.loads(line)
            event["file_line"] = line_number
            events.append(event)

    settlements = load_all_settlements()
    payment_settlements = settlements[
        settlements["transaction_type"] == "payment"
    ]

    batches = reconcile_settlement_batches()

    print("\nMISSING PAYMENT SETTLEMENT INVESTIGATION")
    print("Orders under investigation:", len(missing_orders))

    orders_with_settlement = set()
    orders_without_settlement = set()
    orders_with_no_captured_event = set()

    for _, order in missing_orders.iterrows():
        order_id = order["order_id"]
        gateway = str(order["gateway"]).lower()
        order_amount_paise = to_paise(order["total"])

        captured_events = [
            event for event in events
            if event.get("order_id") == order_id
            and event.get("event") == "payment.captured"
        ]

        print("\n" + "-" * 65)
        print("Order:", order_id)
        print("Gateway:", gateway)
        print("Order amount (paise):", order_amount_paise)

        if not captured_events:
            print("Captured webhook: NOT FOUND")
            orders_with_no_captured_event.add(order_id)
            continue

        for event in captured_events:
            payment_id = str(event.get("payment_id"))
            event_gateway = str(event.get("gateway", "")).lower()
            event_amount_paise = to_paise(event.get("amount"))

            print("\nWebhook line:", event["file_line"])
            print("Payment ID:", payment_id)
            print("Webhook amount (paise):", event_amount_paise)
            print("Gateway matches order:", event_gateway == gateway)
            print("Amount matches order:",
                  event_amount_paise == order_amount_paise)

            payment_rows = payment_settlements[
                (payment_settlements["reference_id"].astype(str) == payment_id)
                & (payment_settlements["gateway"].astype(str).str.lower() == gateway)
            ]

            if payment_rows.empty:
                print("Settlement: NOT FOUND")
                orders_without_settlement.add(order_id)
                continue

            orders_with_settlement.add(order_id)
            print("Settlement: FOUND")

            for _, settlement in payment_rows.iterrows():
                settlement_id = str(settlement["settlement_id"])

                print("Settlement ID:", settlement_id)
                print("Settlement amount (paise):",
                      settlement["amount_paise"])
                print("Settlement amount matches webhook:",
                      int(settlement["amount_paise"]) == event_amount_paise)

                bank_rows = batches[
                    (batches["gateway"].astype(str).str.lower() == gateway)
                    & (batches["settlement_id"].astype(str) == settlement_id)
                ]

                if bank_rows.empty:
                    print("Bank batch: NOT FOUND")
                else:
                    print(
                        bank_rows[
                            [
                                "net_amount_paise",
                                "bank_amount_paise",
                                "reconciliation_status",
                            ]
                        ].to_string(index=False)
                    )

    print("\nSUMMARY")
    print("Orders investigated:", len(missing_orders))
    print("Orders with settlement evidence:", len(orders_with_settlement))
    print("Orders without settlement evidence:",
          len(orders_without_settlement))
    print("Orders without captured webhook:",
          len(orders_with_no_captured_event))

    print(
        "\nReminder: webhook signatures are not verified by this script. "
        "Treat webhook records as investigation leads."
    )


if __name__ == "__main__":
    main()
