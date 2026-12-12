#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SKILL_PATH = BASE_DIR / ".opencode/skills/shirt-exchange/SKILL.md"
STORE_PATH = BASE_DIR / "data/store.json"
TASK_PATH = BASE_DIR / "data/task.json"
CLI_PATH = BASE_DIR / "scripts/store_cli.py"

ENDPOINT_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": "Fetch an order by order_id and verify customer ownership against task.json.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_exchange_eligibility",
            "description": "Check whether an order item is eligible for exchange.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "item_id": {"type": "string"},
                },
                "required": ["order_id", "item_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "Check available stock quantity for a product_id and target size.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "size": {"type": "string"},
                },
                "required": ["product_id", "size"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_exchange_by_request_id",
            "description": "Look up an existing exchange by idempotent request_id.",
            "parameters": {
                "type": "object",
                "properties": {"request_id": {"type": "string"}},
                "required": ["request_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "initiate_exchange",
            "description": "Initiate an exchange after order verification, eligibility, inventory check, and customer confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "item_id": {"type": "string"},
                    "size": {"type": "string"},
                    "request_id": {"type": "string"},
                },
                "required": ["order_id", "item_id", "size", "request_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_human",
            "description": "Create a human support ticket when an order is unverified/mismatched, ineligible, out of stock, or blocked.",
            "parameters": {
                "type": "object",
                "properties": {"reason": {"type": "string"}},
                "required": ["reason"],
            },
        },
    },
]

CONFIRM_WORDS = {"yes", "y", "yeah", "yep", "confirm", "confirmed", "proceed", "go ahead", "sure", "ok", "okay"}


def run_cli(subcmd: str, *args: str) -> dict:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), subcmd, *args],
        capture_output=True,
        text=True,
        cwd=str(BASE_DIR),
    )
    output = proc.stdout.strip() or proc.stderr.strip()
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return {"ok": False, "error": "invalid_cli_output", "raw": output}


def execute_tool(name: str, arguments: dict) -> dict:
    task = json.loads(TASK_PATH.read_text(encoding="utf-8"))
    if name == "get_order":
        return run_cli("get_order", arguments["order_id"])
    if name == "check_exchange_eligibility":
        return run_cli("check_exchange_eligibility", arguments["order_id"], arguments["item_id"])
    if name == "check_inventory":
        return run_cli("check_inventory", arguments["product_id"], arguments["size"])
    if name == "get_exchange_by_request_id":
        return run_cli("get_exchange_by_request_id", arguments["request_id"])
    if name == "initiate_exchange":
        if not task.get("customer_confirmed"):
            return {
                "ok": False,
                "error": "customer_confirmation_required",
                "message": "Ask the customer to confirm order_id, item_id, and requested_size before initiating.",
            }
        return run_cli(
            "initiate_exchange",
            arguments["order_id"],
            arguments["item_id"],
            arguments["size"],
            arguments["request_id"],
        )
    if name == "escalate_to_human":
        return run_cli("escalate_to_human", arguments["reason"])
    return {"ok": False, "error": f"unknown_tool:{name}"}


def build_instructions() -> str:
    skill_text = SKILL_PATH.read_text(encoding="utf-8") if SKILL_PATH.exists() else ""
    task_text = TASK_PATH.read_text(encoding="utf-8") if TASK_PATH.exists() else "{}"
    store_text = STORE_PATH.read_text(encoding="utf-8") if STORE_PATH.exists() else "{}"
    return (
        f"{skill_text}\n\n"
        f"Current task.json:\n{task_text}\n\n"
        f"Current store.json:\n{store_text}"
    )


def maybe_record_confirmation(user_message: str) -> None:
    if not TASK_PATH.exists():
        return
    task = json.loads(TASK_PATH.read_text(encoding="utf-8"))
    if task.get("order_verified") and task.get("eligible") and task.get("inventory_available"):
        cleaned = user_message.lower().strip().rstrip(".!")
        if cleaned in CONFIRM_WORDS or any(w in cleaned for w in ("yes", "confirm", "proceed", "go ahead")):
            task["customer_confirmed"] = True
            TASK_PATH.write_text(json.dumps(task, indent=2) + "\n", encoding="utf-8")


def call_chat_completions(api_key: str, payload: dict, timeout: float = 25.0) -> dict:
    req = urllib.request.Request(
        ENDPOINT_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from Gemini API: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network/timeout error calling Gemini API: {exc.reason}") from exc


def run_turn(user_message: str, messages: list, model: str = "gemini-3.5-flash-lite") -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")

    maybe_record_confirmation(user_message)
    messages[0]["content"] = build_instructions()
    messages.append({"role": "user", "content": user_message})

    for _ in range(12):
        print("[calling model...]", flush=True)
        data = call_chat_completions(
            api_key=api_key,
            payload={
                "model": model,
                "messages": messages,
                "tools": TOOLS,
            },
            timeout=25.0,
        )
        msg = data["choices"][0]["message"]
        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            reply = msg.get("content") or ""
            messages.append({"role": "assistant", "content": reply})
            return reply

        messages.append(msg)
        for call in tool_calls:
            fn = call["function"]
            fn_name = fn["name"]
            args = json.loads(fn.get("arguments") or "{}")
            print(f"[tool: {fn_name} {args}]", flush=True)
            result = execute_tool(fn_name, args)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result),
                }
            )

    return "Reached maximum tool loop iterations."


def main():
    parser = argparse.ArgumentParser(description="Shirt exchange agent")
    parser.add_argument("prompt", nargs="*", help="Optional single message (omit for interactive chat)")
    parser.add_argument("--model", default="gemini-3.5-flash-lite", help="Gemini model ID")
    args = parser.parse_args()

    messages = [{"role": "system", "content": build_instructions()}]

    if args.prompt:
        print(run_turn(" ".join(args.prompt).strip(), messages, model=args.model))
        return

    print("Shirt Exchange Chat (type 'reset' to reset demo, or 'exit' to quit)\n")
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break
        if user_input.lower() == "reset":
            subprocess.run([sys.executable, str(BASE_DIR / "scripts/reset_demo.py")], check=False)
            messages = [{"role": "system", "content": build_instructions()}]
            continue
        reply = run_turn(user_input, messages, model=args.model)
        print(f"\nAgent: {reply}\n")


if __name__ == "__main__":
    main()
