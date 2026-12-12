---
name: shirt-exchange
description: Guarded workflow for verifying order ownership, checking shirt exchange eligibility and inventory, gating on explicit customer confirmation, and executing exchanges or human escalation.
---

# Shirt-Exchange Workflow

Use `python3 scripts/store_cli.py` in order:

## 1. Pre-Checks
- Check state: `python3 scripts/store_cli.py snapshot`
- Verify order: `python3 scripts/store_cli.py get-order 18472`
- Check eligibility: `python3 scripts/store_cli.py check-eligibility 18472 LI-02`
- Check inventory: `python3 scripts/store_cli.py check-inventory SHIRT-01 M`

## 2. Pause for User
- If `status` is `waiting_for_user` and `waiting_for` is `customer_confirmation`, stop and ask:
  "Your order is eligible and the medium is available. Please confirm that you want to proceed with the exchange."
- If `waiting_for` is `alternative_choice`, stop and ask:
  "The medium is out of stock. Would you like me to check another size or have a human review the request?"

## 3. Confirmed Exchange
Only after explicit customer confirmation:
- Generate confirmation and idempotency key: `python3 scripts/store_cli.py approve-exchange`
- Initiate exchange with the returned `request_id`:
  `python3 scripts/store_cli.py initiate-exchange 18472 LI-02 M <request_id>`
- Respond:
  "Your exchange has been initiated. Exchange ID: <exchange_id>. The replacement has not shipped yet."

## 4. Escalate to Human
When a verified order requires human review or policy exception:
- Run: `python3 scripts/store_cli.py escalate-to-human 18472 "<reason>"`
- Respond:
  "Your request has been passed to human support. Ticket: <ticket_id>."
