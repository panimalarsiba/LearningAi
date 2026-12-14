# The two pitches — 15 minutes total (Part 11 style)

## Pitch 1 — Business owner (7 minutes)

"You buy outcomes — fewer false alarms, faster response, evidence in two minutes —
priced honestly, measured monthly, in writing." (Handbook Module 26)

1. **Your pain, in your numbers (2 min).** Discovery Q2/Q7: what happens at night,
   and which number hurts — false alarms, slow answer, or lost evidence?
2. **What you get (2 min).** One alert per real event, not five. Dogs and lightning
   do not page your guards — we measured both in the lab (dog score 0.695, not a
   person; flashes gave zero false person events).
3. **Evidence in two minutes (1 min).** Event, snapshot, clip, one incident pack —
   dock and fence views merged into one story.
4. **Price in three layers (1 min).** Base platform, AI tier, managed service.
   Sized from measurements, not brochures.
5. **Your exit safety (1 min).** Pilot first: 2 cameras, 2 weeks, your guards judge.
   You sign three things at go-live — UAT results, security schedule, SLA numbers.
   Nothing is "trusted"; everything is witnessed.

Close: "If the pilot numbers miss, you do not roll out. That is the deal."

## Pitch 2 — Solution architect (8 minutes)

"The delivery system is modular: every commercial artefact traces to an engineering
module with evidence. That's why the SLA is credible." (Handbook Module 26)

1. **Native core (2 min).** Frigate does capture, motion gate, detection, tracking,
   zones, snapshots, retention cleanup. Verified: 0.18.4 live, zones `dock_person` /
   `fence_line`, retention delete proven, verifier `passed: true`.
2. **Honest gaps (2 min).** Watchdog does not restart a killed capture process —
   recovery is container restart, minutes. Browser push and model summaries are
   not proven. We sell them only as pilot options, labelled PROPOSAL.
3. **Capacity truth (2 min).** Decoder and detector are separate budgets.
   Lab: 5 cameras pushed the CPU detector past 215%. Your 8-camera quote is
   sized at pilot, with a 25% headroom rule and disk maths from your real bitrates.
4. **Security as contract (1 min).** 8971 login only; 5000 never public; MQTT
   password + ACL (anonymous refused, measured); restream on localhost.
5. **The flywheel (1 min).** Monthly false-alarm analysis, placement review,
   model evals, capacity report. The system gets better because we measure it.

Close: "Every row in this proposal cites a module. Ask for any row — we show the evidence."
