#!/usr/bin/env python3
import json
import sys
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STORE_PATH = DATA_DIR / "store.json"
TASK_PATH = DATA_DIR / "task.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def update_status(task: dict):
    if task.get("exchange_id"):
        task["status"], task["waiting_for"] = "completed", None
    elif task.get("ticket_id"):
        task["status"], task["waiting_for"] = "escalated", None
    elif task.get("eligible") is False:
        task["status"], task["waiting_for"] = "blocked", None
    elif task.get("inventory_available") is False:
        task["status"], task["waiting_for"] = "waiting_for_user", "alternative_choice"
    elif (
        task.get("order_verified") is True
        and task.get("eligible") is True
        and task.get("inventory_available") is True
        and not task.get("customer_confirmed")
    ):
        task["status"], task["waiting_for"] = "waiting_for_user", "customer_confirmation"


def consume_tool_call(task: dict):
    calls = int(task.get("tool_calls", 0))
    limit = int(task.get("max_tool_calls", 12))
    if calls >= limit:
        return False, {"ok": False, "error": "max_tool_calls_exceeded"}
    task["tool_calls"] = calls + 1
    return True, None


def cmd_get_order(args):
    if not args:
        return {"ok": False, "error": "missing_order_id"}
    order_id = args[0]
    store = load_json(STORE_PATH)
    task = load_json(TASK_PATH)

    allowed, err = consume_tool_call(task)
    if not allowed:
        save_json(TASK_PATH, task)
        return err

    order = store.get("orders", {}).get(order_id)
    if not order:
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "order_not_found", "order_id": order_id}

    expected_customer = task.get("customer_id")
    order_customer = order.get("customer_id")
    matches = expected_customer is None or order_customer == expected_customer
    task["order_verified"] = bool(matches)
    if not matches:
        task["status"] = "blocked"

    update_status(task)
    save_json(TASK_PATH, task)
    return {"ok": True, "order": order, "customer_matches": matches}


def cmd_check_eligibility(args):
    if len(args) < 2:
        return {"ok": False, "error": "usage: check_exchange_eligibility <order_id> <item_id>"}
    order_id, item_id = args[0], args[1]
    store = load_json(STORE_PATH)
    task = load_json(TASK_PATH)

    allowed, err = consume_tool_call(task)
    if not allowed:
        save_json(TASK_PATH, task)
        return err

    order = store.get("orders", {}).get(order_id)
    if not order:
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "order_not_found"}

    item = order.get("item", {})
    if item.get("line_item_id") != item_id:
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "item_not_found_in_order"}

    eligible = bool(item.get("exchange_eligible", False))
    task["eligible"] = eligible
    update_status(task)
    save_json(TASK_PATH, task)
    return {"ok": True, "order_id": order_id, "item_id": item_id, "eligible": eligible}


def cmd_check_inventory(args):
    if len(args) < 2:
        return {"ok": False, "error": "usage: check_inventory <product_id> <size>"}
    product_id, size = args[0], args[1]
    store = load_json(STORE_PATH)
    task = load_json(TASK_PATH)

    allowed, err = consume_tool_call(task)
    if not allowed:
        save_json(TASK_PATH, task)
        return err

    sizes = store.get("inventory", {}).get(product_id, {})
    qty = int(sizes.get(size, 0))
    available = qty > 0
    task["inventory_available"] = available
    update_status(task)
    save_json(TASK_PATH, task)
    return {"ok": True, "product_id": product_id, "size": size, "quantity": qty, "available": available}


def cmd_get_exchange_by_request_id(args):
    if not args:
        return {"ok": False, "error": "missing_request_id"}
    request_id = args[0]
    store = load_json(STORE_PATH)
    existing = store.get("exchanges_by_request_id", {}).get(request_id)
    return {"ok": True, "request_id": request_id, "found": existing is not None, "exchange": existing}


def cmd_initiate_exchange(args):
    if len(args) < 4:
        return {"ok": False, "error": "usage: initiate_exchange <order_id> <item_id> <size> <request_id>"}
    order_id, item_id, size, request_id = args[0], args[1], args[2], args[3]
    store = load_json(STORE_PATH)
    task = load_json(TASK_PATH)

    exchanges = store.setdefault("exchanges_by_request_id", {})
    if request_id in exchanges:
        existing = exchanges[request_id]
        task["exchange_id"] = existing["exchange_id"]
        task["request_id"] = request_id
        update_status(task)
        save_json(TASK_PATH, task)
        return {"ok": True, "idempotent_replay": True, "exchange": existing}

    allowed, err = consume_tool_call(task)
    if not allowed:
        save_json(TASK_PATH, task)
        return err

    if not task.get("order_verified"):
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "order_not_verified"}
    if task.get("eligible") is not True:
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "not_eligible"}
    if task.get("inventory_available") is not True:
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "inventory_not_available"}
    if not task.get("customer_confirmed"):
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "customer_confirmation_required"}

    order = store.get("orders", {}).get(order_id, {})
    product_id = order.get("item", {}).get("product_id", "SHIRT-01")
    inv = store.setdefault("inventory", {}).setdefault(product_id, {})
    qty = int(inv.get(size, 0))
    if qty <= 0:
        task["inventory_available"] = False
        update_status(task)
        save_json(TASK_PATH, task)
        return {"ok": False, "error": "out_of_stock"}

    inv[size] = qty - 1
    exchange_record = {
        "exchange_id": f"EX-{uuid.uuid4().hex[:8].upper()}",
        "request_id": request_id,
        "order_id": order_id,
        "item_id": item_id,
        "product_id": product_id,
        "new_size": size,
        "status": "initiated",
    }
    exchanges[request_id] = exchange_record
    task["exchange_id"] = exchange_record["exchange_id"]
    task["request_id"] = request_id
    update_status(task)

    save_json(STORE_PATH, store)
    save_json(TASK_PATH, task)
    return {"ok": True, "idempotent_replay": False, "exchange": exchange_record}


def cmd_escalate_to_human(args):
    reason = args[0] if args else "manual_escalation"
    store = load_json(STORE_PATH)
    task = load_json(TASK_PATH)

    allowed, err = consume_tool_call(task)
    if not allowed:
        save_json(TASK_PATH, task)
        return err

    ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
    tickets = store.setdefault("tickets", {})
    ticket = {
        "ticket_id": ticket_id,
        "order_id": task.get("order_id"),
        "customer_id": task.get("customer_id"),
        "reason": reason,
        "status": "open",
    }
    tickets[ticket_id] = ticket
    task["ticket_id"] = ticket_id
    update_status(task)

    save_json(STORE_PATH, store)
    save_json(TASK_PATH, task)
    return {"ok": True, "ticket": ticket}


COMMANDS = {
    "get_order": cmd_get_order,
    "check_exchange_eligibility": cmd_check_eligibility,
    "check_inventory": cmd_check_inventory,
    "get_exchange_by_request_id": cmd_get_exchange_by_request_id,
    "initiate_exchange": cmd_initiate_exchange,
    "escalate_to_human": cmd_escalate_to_human,
}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "error": "missing_command"}, indent=2))
        sys.exit(1)

    cmd_name = sys.argv[1]
    handler = COMMANDS.get(cmd_name)
    if not handler:
        print(json.dumps({"ok": False, "error": "unknown_command", "command": cmd_name}, indent=2))
        sys.exit(1)

    result = handler(sys.argv[2:])
    print(json.dumps(result, indent=2))
    if not result.get("ok", False):
        sys.exit(1)


if __name__ == "__main__":
    main()
