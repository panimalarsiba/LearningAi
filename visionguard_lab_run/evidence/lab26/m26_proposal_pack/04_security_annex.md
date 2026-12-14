# Security annex — contract schedule (from Module 23)

Contents (Handbook Module 26, answer 5): zones diagram, ports matrix, auth design,
retention/erasure schedule, verifier mapping, incident-response plan.

## Ports matrix (measured in lab run 2)

| Port | Exposure | Auth | Evidence |
|---|---|---|---|
| 8971 (UI/API) | Only port that faces users | Login + token. 401 without, 200 with. Bad token 401. | Lab 14, Lab 23 |
| 5000 (internal API) | Container only, never public | None — must stay internal | Lab 23: `000` from host |
| 8554 / 8555 (restream/WebRTC) | Bound to 127.0.0.1 only in lab | None — keep off public nets | Lab 23 run 2, `ss` output |
| 1883 (MQTT) | Local network only | Password + ACL. Anonymous refused rc=5, authorised rc=0 | Lab 15 run 2 |

## Auth design

- 8971: password login → token cookie. Passwords hashed by Frigate.
- MQTT: `allow_anonymous false`, password file, ACL: user `frigate` may use `frigate/#` only.
- Frigate MQTT password sits in `config.yml` — set file mode 600 on the host (open point).

## Retention and erasure

- Lab policy: continuous 2 days, motion 2 days (`config.yml`).
- Delete test PROVEN: days 2→0 deleted expired segments in the window
  (52 files/97M → 42 files/39M in 45 s), Lab 12 run 2.
- Erasure automation beyond retention = PROPOSAL, not native.

## Verifier mapping

| Control | Verifier |
|---|---|
| 8971 auth on/off | Lab 14 / Lab 23 checks |
| MQTT anonymous denied | Lab 15 run 2 (rc=5) |
| Retention delete | Lab 12 run 2 |
| Detection truth (person yes, dog not person) | Lab 09 + Lab 21 verifier (`passed: true`) |

## Incident-response plan

1. Camera health alert (Lab 17 liveness) — dead camera pages ops, not guards.
2. Invalid config → Frigate safe mode (Lab 20). Fix config, restart, re-verify.
3. Killed capture process: watchdog did NOT restart it in 120 s in lab (Finding 1).
   Response: `docker restart frigate`, then check stats. This gap must be in the contract honestly.
4. Backup/restore: restore drill proven (Lab 25), RTO = minutes. Encrypted offsite backup = PROPOSAL.
