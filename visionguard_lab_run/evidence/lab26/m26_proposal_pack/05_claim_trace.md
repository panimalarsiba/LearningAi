# Claim trace — every claim → module/verifier, or cut

Rule (Lab 26 TRACE/LOG/DEBUG): every proposal row cites a module or verifier.
A claim with no backing module is cut or marked PROPOSAL. No invented claims.

## KEPT claims (backed by lab evidence)

| # | Claim | Backing |
|---|---|---|
| C1 | Person at the dock at night creates an event with snapshot in the zone | Lab 09, Lab 10, Lab 11, Lab 21 verifier `passed: true` |
| C2 | A dog does not create a person alert (dog label, score 0.695 measured) | Lab 09 run 2, `dog_cam` |
| C3 | Lightning flashes / a moving square do not create false person events while the detector runs | Lab 08 run 2, `flash_cam` det fps 13.5, `wave_cam` det fps 7.6 |
| C4 | Repeated alerts for one event collapse to 1 alert (cooldown dedup + audit row) | Lab 17 prototype run 1+2 |
| C5 | A dead camera raises a liveness alert; live cameras raise none | Lab 17 run 2 (offline event + stats) |
| C6 | Retention delete removes expired recordings inside the window | Lab 12 run 2 (52→42 files) |
| C7 | Anonymous MQTT is refused; authorised client works | Lab 15 run 2, Lab 23 run 2 |
| C8 | Two neighbouring cameras (dock+fence) merge into one incident with both evidence ids | Lab 19 prototype |
| C9 | CPU detector load grows with active cameras; detector is the bottleneck | Lab 24 (215% CPU, 5 cams) |
| C10 | Backup → destroy → restore brings login, events, cameras back | Lab 25 |
| C11 | UI/API at 8971 needs login; internal port 5000 is not on the host | Lab 14, Lab 23 |

## PROPOSAL claims (stated as proposal, never as proven)

| # | Claim | Status |
|---|---|---|
| P1 | AI summaries by a local model (Ollama) | NOT present on lab machine. Rule-made summaries only (Lab 19 run 2). Sell only as pilot option. |
| P2 | Real browser/phone push delivery | Not tested (no browser subscription). Lab 17 stays PARTIAL. |
| P3 | Hardware tier for 8 cameras + disk size | Formula + lab knee given. Real tier/disk must be measured at pilot. CPU-only for 8 cams is NOT proven. |
| P4 | MTTA ≤ 60 s in production | Pilot must measure it. Lab proves event→alert path, not human response. |
| P5 | Encrypted offsite backups, fleet monitoring, NL search | Handbook PROPOSAL items. Not built in lab. |
| P6 | Watchdog restarts a killed capture process | DISPROVEN in lab (Finding 1). Contract must say: recovery = container restart, minutes. |

## CUT claims (said in role-play, removed from pack)

- "Zero false alarms guaranteed" — cut. Lab shows 0 false person on test clips, not a guarantee for all sites.
- "Upgrades never break anything" — cut. Lab 20 shows safe mode on bad config; upgrades need the DR drill.
- "The AI summary understands the scene" — cut. No model was run. Rule text only.
