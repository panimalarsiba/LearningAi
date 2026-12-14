# Debrief — which claim could not be backed? (Lab 26 homework)

Role-play debrief question: "Which claim could not be backed by a module of this
handbook? That gap is your homework."

## Claims we cannot back today (homework list)

1. **"Alerts reach a phone in the browser."** No browser subscription exists in the
   lab (Lab 17 PARTIAL). Homework: add a Web Push subscription in a real browser,
   send one event end-to-end, save the delivery receipt.
2. **"A local AI model writes the incident summary."** No Ollama/model on this machine
   (Lab 19 PARTIAL, rule text only). Homework: run a small local model in the pilot,
   eval summaries against human-written ones before selling the AI tier.
3. **"8 cameras fit the quoted box."** Lab knee is CPU-only on a 6 GB shared host.
   Homework: measure the pilot box with 8 real streams; only then fix tier + disk.
4. **"MTTA ≤ 60 s."** Lab proves machine alert path, not human response.
   Homework: pilot measures ack time with real guards for 2 weeks.
5. **"A killed capture restarts itself."** Disproven (Lab 25 Finding 1).
   Homework or contract honesty: either fix via container-level healthcheck/restart
   policy in pilot, or write "recovery in minutes" into the SLA. We choose honesty.
6. **"Backups are encrypted offsite."** Restore proven; encryption/offsite = PROPOSAL.
   Homework: pilot backup design with key separation + restore drill.

## What we CAN back (keep in every pitch)

Person/dog/flash detection truth, dedup to 1 alert, liveness alerts, retention
delete, MQTT auth, merged incidents, measured capacity, restore drill.
Full trace: `05_claim_trace.md`.
