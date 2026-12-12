# Module 03 — Warehouse Requirement Matrix (Commit: 5cbfe3b)

| Business Problem | Measurable Requirement | Native Frigate Anchor | VisionGuard Addition |
| :--- | :--- | :--- | :--- |
| Unauthorised after-hours entry | Person-in-restricted-zone at night triggers alert <5s from detection | `frigate/config/camera/zone.py`, `frigate/events/maintainer.py`, `frigate/comms/webpush.py` | Rules engine, enterprise channels, dedup |
| Slow manual monitoring | <1 actionable alert per guard-hour | `frigate/review/` (`ReviewSegment`) | False-positive analytics, severity routing |
| Delayed response | MTTA <=60s; ack via mobile/review flow | Review UI & API (`frigate/api/`, `frigate/review/`) | Notification service, incident states & SLA timers |
| Slow evidence retrieval | Any incident clip + context retrievable in <=2m | `frigate/record/`, `frigate/embeddings/`, `frigate/api/export.py` | Incident-evidence bundles, case export |
| No central reporting | Daily/weekly incident report generated automatically | PROPOSAL (none natively) | Incident store + report generator |
| Dock loitering (added use case) | Loitering person at dock door flagged per rule | `frigate/config/camera/zone.py`, `frigate/track/` | Dwell/loitering rules & escalation |
| High-value cage (added use case) | Restricted-cage access triggers immediate alert & clip | `frigate/config/camera/zone.py`, `frigate/record/` | Strict policy enforcement & config-diff audit |
| Parking lot monitoring (added use case) | Vehicle/perimeter activity tracked with low false alerts | `frigate/config/camera/zone.py`, `frigate/config/camera/mask.py` | Cross-camera correlation & anomaly rules |
