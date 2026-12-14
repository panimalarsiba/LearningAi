# SLA design — numbers, measurement, remedies (Module 26 answer 8)

All targets below are PROPOSAL until the pilot measures them (Gate G1).

| Metric | Definition | Measured how | Lab basis | Remedy if missed |
|---|---|---|---|---|
| Recovery time (honest uptime) | Minutes from stopped to detecting again | Container/watchdog logs + stats fps returns | Lab 25: restore in minutes; killed capture NOT auto-restarted — restart needed | Service credit |
| MTTA (mean time to acknowledge) | Alert sent → guard ack | Incident store timestamps (pilot) | Lab proves alert path only; human time unmeasured | Service credit |
| Notification delivery % | Alerts sent / alerts raised | Audit rows in notify prototype model | Lab 17: 1 alert per event, dedup proven | Service credit |
| Verifier pass rate | Nightly verifiers green / total | Verdict JSONs (Module 22 pattern) | Lab 21 verifier pattern exists | Fix plan, then credit |
| Security-patch currency | Days behind upstream security fix | Image digest + release check monthly | Pin image digest in quote | Credit if > agreed days |
| Camera-online % | Cameras with fps > 0 / total | `/api/stats` per camera | Lab 24/17 stats checks | Credit |

Measurement home: Module 22 dashboards (stats + metrics endpoints proven in Lab 22).
No SLA number is signed at proposal. Numbers are signed at Gate G4 after pilot data.
