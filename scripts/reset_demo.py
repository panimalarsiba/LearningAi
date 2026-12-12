#!/usr/bin/env python3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INITIAL_STORE = {
    "orders": {
        "18472": {
            "order_id": "18472",
            "customer_id": "demo_customer",
            "item": {
                "line_item_id": "LI-02",
                "product_id": "SHIRT-01",
                "name": "Classic Cotton Shirt",
                "size": "S",
                "exchange_eligible": True,
            },
        },
        "99999": {
            "order_id": "99999",
            "customer_id": "someone_else",
            "item": {
                "line_item_id": "OTHER",
                "product_id": "SHIRT-01",
                "name": "Classic Cotton Shirt",
                "size": "S",
                "exchange_eligible": True,
            },
        },
    },
    "inventory": {
        "SHIRT-01": {"S": 7, "M": 12, "L": 3}
    },
    "exchanges_by_request_id": {},
    "tickets": {},
}

INITIAL_TASK = {
    "customer_id": "demo_customer",
    "order_id": "18472",
    "item_id": "LI-02",
    "requested_size": "M",
    "status": "in_progress",
    "completed_steps": [],
    "waiting_for": None,
    "customer_confirmed": False,
    "request_id": None,
    "exchange_id": None,
    "ticket_id": None,
    "eligible": None,
    "inventory_available": None,
    "order_verified": False,
    "tool_calls": 0,
    "max_tool_calls": 12,
}


def main():
    (DATA_DIR / "store.json").write_text(
        json.dumps(INITIAL_STORE, indent=2) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "task.json").write_text(
        json.dumps(INITIAL_TASK, indent=2) + "\n", encoding="utf-8"
    )
    print("Reset data/store.json and data/task.json to initial state.")


if __name__ == "__main__":
    main()
