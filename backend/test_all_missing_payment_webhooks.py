
import json

from pathlib import Path

from backend.services.payment_matcher import (
    match_payments_with_orders,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEBHOOK_FILE = PROJECT_ROOT / "data" / "webhook_events.jsonl"


def main():
    matched = match_payments_with_orders()

    missing_orders = (
        matched[matched["payment_id"].isna()]
        [["order_id", "gateway", "total"]]
        .drop_duplicates()
    )

    webhook_events = []

    with open(WEBHOOK_FILE, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            event = json.loads(line)
            event["file_line"] = line_number
            webhook_events.append(event)

    print("\nMISSING PAYMENT WEBHOOK INVESTIGATION")
    print("Missing orders:", len(missing_orders))

    found_count = 0

    for _, order in missing_orders.iterrows():
        order_id = order["order_id"]

        events = [
            event for event in webhook_events
            if event.get("order_id") == order_id
        ]

        print("\n" + "-" * 65)
        print(
            f"Order: {order_id} | "
            f"Gateway: {order['gateway']} | "
            f"Amount: ₹{order['total']:.2f}"
        )

        if not events:
            print("Webhook events: NONE")
            continue

        found_count += 1
        print("Webhook events:", len(events))

        for event in events:
            print(
                f"Line: {event['file_line']} | "
                f"Type: {event.get('event')} | "
                f"Payment ID: {event.get('payment_id')} | "
                f"Amount: {event.get('amount')} | "
                f"Gateway: {event.get('gateway')}"
            )

    print("\nSUMMARY")
    print("Orders with matching webhook events:", found_count)
    print("Orders without matching webhook events:",
          len(missing_orders) - found_count)

    print(
        "\nNOTE: Webhook events are investigation leads only. "
        "They are not accepted as payment proof until signatures "
        "are verified and financial evidence is checked."
    )


if __name__ == "__main__":
    main()
