from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

TARGET_ORDER = "PG101533"
WEBHOOK_FILE = DATA_DIR / "webhook_events.jsonl"

matching_events = []

with open(WEBHOOK_FILE, "r", encoding="utf-8") as file:

    for line_number, line in enumerate(file, start=1):

        event = json.loads(line)

        if event.get("order_id") == TARGET_ORDER:
            matching_events.append({
                "line_number": line_number,
                "event": event
            })

print(f"\n--- WEBHOOK INVESTIGATION: {TARGET_ORDER} ---")
print(f"Matching events: {len(matching_events)}")

for item in matching_events:

    event = item["event"]

    print("\n" + "-" * 55)
    print(f"File line: {item['line_number']}")
    print(f"Event type: {event.get('event')}")
    print(f"Event time: {event.get('at')}")
    print(f"Gateway: {event.get('gateway')}")
    print(f"Payment ID: {event.get('payment_id')}")
    print(f"Amount: {event.get('amount')}")
    print(f"Refund ID: {event.get('refund_id')}")