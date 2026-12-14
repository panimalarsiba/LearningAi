# Module 26 — Dry-Run the Deal — Proposal Pack (Warehouse)

Role-play map (Lab 26): client = warehouse owner. Team = seller.
Each claim in this pack cites a module or verifier. See `05_claim_trace.md`.

| File | Content |
|---|---|
| `01_discovery_10_questions.md` | 10 discovery questions in order |
| `02_proposal_and_scope.md` | Offer in 3 layers + scope matrix |
| `03_delivery_plan_and_gates.md` | Lab → pilot → rollout → UAT → go-live, with gates |
| `04_security_annex.md` | Security schedule for the contract |
| `05_claim_trace.md` | Claim → module/verifier evidence. Cut list |
| `06_uat_plan.md` | UAT sign-off plan (3 signatures) |
| `07_training_plan.md` | Training for operators and managers |
| `08_sla_design.md` | SLA numbers, measurement, remedies |
| `09_pitches_15min.md` | Business-owner pitch + solution-architect pitch |
| `10_revision_answers.md` | Answers to the 10 revision questions |
| `11_debrief_gaps.md` | Debrief: claims we cannot back. Homework |

Live evidence basis (measured on this machine, 2026-12-14):

- Frigate 0.18.4, CPU detector, 5 cameras: detector process 215–219% CPU,
  inference 18–26 ms, full-system CPU 33.3% (`evidence/lab24/second_run.txt`).
- Cameras now: lab_cam 3.8/3.1, neg_cam 2.0/0.0, flash_cam 5.0/15.8,
  dog_cam 5.0/5.0, wave_cam 5.0/7.6 (camera_fps / detection_fps).
- Zones in live config: `dock_person`, `fence_line` (4-point polygons).
- Config hash (sha256): 81e3b2e942ccf79c7b9a00651f19ff9c81e2808d841548768384601af2ca00ac
