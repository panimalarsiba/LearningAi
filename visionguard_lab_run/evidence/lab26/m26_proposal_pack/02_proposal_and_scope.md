# Proposal and scope — warehouse

Offer = 3 layers (Handbook Module 26, answer 2). Price from measured capacity (Module 24).

| Layer | What client gets | Built from |
|---|---|---|
| **Base platform** (per site/month) | Frigate deployment + VisionGuard platform: notifications with dedup, incident store, dashboards. Cameras, zones, retention set up. | M03 matrix, M11 zones, M20 bring-up, M17 notify (prototype) |
| **AI tier** (usage caps) | Plain-language incident summaries, natural-language search, false-alarm analysis. Local model option. | M19 correlate + rule summaries (model NOT proven — see trace) |
| **Managed service** (per month) | Monitoring, upgrades, backup/restore drills, monthly health report, camera-placement review. | M22 dashboards, M25 DR, M24 capacity |

# Scope matrix (from Module 03 requirement matrix)

| Requirement | Native Frigate? | VisionGuard part | Evidence |
|---|---|---|---|
| Person in dock zone at night → alert once, not 5 times | Partial (event + snapshot yes, dedup no) | Rules + cooldown + audit row | Lab 17 prototype, `evidence/lab17/` |
| Fence-line crossing | Zone polygon yes (4-point) | Alert rule by zone | Lab 11, live `fence_line` |
| Dog/animal alarms must not page guards | Label `dog` yes (score 0.695 measured) | Label filter in rules | Lab 09, `dog_cam` |
| Lightning/flash must not cause false person | Motion gate yes | Threshold tuning | Lab 08, `flash_cam` |
| Camera dies at night → someone notices | Stats show fps | Liveness alert (added run 2) | Lab 17 second run |
| Evidence in 2 minutes | Snapshot/clip on disk yes | Incident pack with evidence ids | Lab 19 prototype |
| Retention delete works | Cleanup workers yes | Policy: 2 days continuous in lab | Lab 12 second run |

# Hardware quote (Module 24, warehouse = 8 cameras)

Assignment: "8 cameras, measured knee, chosen tier, disk maths, headroom statement."

Measured on this lab (CPU detector, 6 GB host — NOT a client box):

- 2 cams @5 fps detect: CPU 21.6%, det fps 30.2 (run 1).
- 1 cam @10 fps detect: CPU 27.5%, det fps 44.8 (run 1).
- 5 cams live: detector process 215–219% CPU, inference 18–26 ms,
  full-system CPU 33.3% (run 2). Detector is the bottleneck.

Rule: decode budget and inference budget are separate (Module 24).
Headroom rule: keep load at or below 75% of the measured knee.

Tier choice for an 8-camera warehouse (PROPOSAL — must be re-measured on the client's box at pilot):

| Tier | Detector | When it fits |
|---|---|---|
| Tier 1 (CPU box) | CPU backend, 5 fps detect | Small sites only. Our lab proves CPU saturates fast: 5 cams already used 2+ cores in the detector process alone. Do NOT quote Tier 1 for 8 cams without a pilot measurement. |
| Tier 2 (GPU/NPU box) | Verified GPU/NPU backend for the chosen hardware | Default quote for 8 cams. Exact device = pilot test. |
| Tier 3 (larger box) | Bigger GPU/NPU or 2nd node | Growth past knee, or 10 fps detect required. |

Disk maths (formula, fill with client bitrates at pilot):
`GB/day = bitrate_kbps × cameras × 86400 / 8 / 1_000_000`
Example at 2000 kbps × 8 cams: 2000×8×86400/8/1e6 = 172.8 GB/day → 2 days continuous ≈ 346 GB, motion-only far less. Measure real bitrate from the client cameras in discovery (Q1), then size the disk. Never quote disk from vendor slides.
