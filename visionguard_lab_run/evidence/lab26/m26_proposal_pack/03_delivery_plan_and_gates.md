# Delivery plan — gates with evidence at each step

Basis: Handbook Module 26, answer 3. No gate is passed on words. Each gate needs evidence files.

| Gate | Work | Evidence to pass | Owner |
|---|---|---|---|
| **G0 Lab acceptance** | Build lab stack: Frigate + MQTT auth + zones + verifier | Lab report (Modules 20–21 evidence), verifier verdict JSON, config hash | Engineer |
| **G1 Pilot** (2 cameras, 2 weeks) | Client guards use it daily. Measure MTTA (time to answer). Tune zones/thresholds. | Pilot log: events, false alarms, MTTA numbers, before/after placement scores | Engineer + client ops |
| **G2 Full rollout** | All cameras, zone plan from walkthrough | Zone & config plan signed (Module 11), capacity statement from pilot knee (Module 24) | Engineer |
| **G3 UAT** | Run the 31-case UAT matrix (Part 8) with client witness | Signed UAT matrix: actual result, pass/fail, defect id, witness initials, timestamp per case | QA + client witness |
| **G4 Go-live** | SLA clock starts. Monthly report begins. | 3 signatures: UAT matrix, security schedule, SLA definitions (answer 6) | Client + seller |

Migration from the old NVR (answer 4):

- Transfers: camera inventory, credentials, retention policy.
- Does not transfer: proprietary event formats, old NVR AI features.
- Method: parallel run 2 weeks (both systems live), then cutover.
  Old recorder stays as archive until its retention lapses. (PROPOSAL)
