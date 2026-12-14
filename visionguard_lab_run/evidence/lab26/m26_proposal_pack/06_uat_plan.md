# UAT plan — who signs what

Rules (Handbook Part 8 + Module 26 answer 6): each executed case records actual
result, pass/fail, defect reference (VG issue id), witness initials, timestamp.
HTTP 200 with no world-effect evidence = FAIL by definition.

## Three signatures at go-live (no ambiguity)

1. **UAT matrix** — the 31-case Part 8 suite, executed with the client witness present. Client signs the results.
2. **Security schedule** — the annex (`04_security_annex.md`): ports, auth, retention, verifier mapping.
3. **SLA definitions** — numbers + measurement method + remedies (`08_sla_design.md`).

## Lab-scope UAT subset we already executed (evidence, not a client witness)

| Case area | Lab evidence | Result |
|---|---|---|
| Detection truth (person / no-person) | Lab 09 + Lab 21 verifier | PASS (`passed: true`) |
| Motion matrix (threshold, mask, flash, wave) | Lab 08 run 2 | PASS |
| Retention delete | Lab 12 run 2 | PASS |
| MQTT auth + ACL | Lab 15 run 2 | PASS |
| Security ports/auth | Lab 23 run 2 | PASS |
| Load measurement | Lab 24 run 2 | PASS (knee not plotted) |
| Backup/restore drill | Lab 25 | PASS with 1 finding (watchdog) |
| Browser push | Lab 17 | NOT TESTED — no browser subscription |
| Model summary | Lab 19 | NOT TESTED — no model on machine |

Client-witnessed execution of the full 31 cases happens at pilot (Gate G3).
This lab run is the rehearsal, not the signature.
