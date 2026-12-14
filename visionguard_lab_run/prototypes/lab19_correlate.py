#!/usr/bin/env python3
"""Lab 19 prototype: event correlation slice.

Buffer Frigate events, merge same label on adjacent cameras within DELTA seconds,
emit one incident with evidence ids, and validate the incident schema.
"""
import json
import sys

ADJACENT = {("dock", "fence"), ("fence", "dock")}
DELTA = 15
BUFFER = 30

INCIDENT_SCHEMA = {
    "type": "object",
    "required": ["incident_id", "label", "camera", "evidence_ids", "window"],
    "properties": {
        "incident_id": {"type": "string"},
        "label": {"type": "string"},
        "cameras": {"type": "array"},
        "evidence_ids": {"type": "array", "minItems": 1},
        "window": {"type": "array", "minItems": 2},
    },
}


def adjacent(a: str, b: str) -> bool:
    return (a, b) in ADJACENT


def correlate(events: list[dict]) -> list[dict]:
    events = sorted(events, key=lambda e: e["start_time"])
    incidents: list[dict] = []
    for ev in events:
        joined = False
        for inc in incidents:
            if (
                inc["label"] == ev["label"]
                and ev["id"] not in inc["evidence_ids"]
                and any(
                    adjacent(ev["camera"], c) for c in inc["cameras"]
                )
                and -DELTA <= ev["start_time"] - inc["window"][1] <= DELTA
            ):
                inc["cameras"].append(ev["camera"])
                inc["evidence_ids"].append(ev["id"])
                inc["window"][1] = ev["start_time"]
                joined = True
                break
        if not joined:
            incidents.append(
                {
                    "incident_id": f"inc-{ev['id']}",
                    "label": ev["label"],
                    "camera": ev["camera"],
                    "cameras": [ev["camera"]],
                    "evidence_ids": [ev["id"]],
                    "window": [ev["start_time"], ev["start_time"]],
                }
            )
    return incidents


def validate(inc: dict) -> list[str]:
    """Small JSON-schema subset check (no jsonschema dependency)."""
    errs = []
    for req in INCIDENT_SCHEMA["required"]:
        if req not in inc:
            errs.append(f"missing {req}")
    if not isinstance(inc.get("evidence_ids", []), list) or not inc.get("evidence_ids"):
        errs.append("evidence_ids must be a non-empty array")
    if len(inc.get("window", [])) != 2:
        errs.append("window must have 2 values")
    return errs


def summarize(incidents: list[dict]) -> list[str]:
    """Plain, deterministic summary text. No model call; same events give same text."""
    out = []
    for inc in incidents:
        cams = ", ".join(inc.get("cameras") or [inc.get("camera", "unknown")])
        ns = inc.get("window", [0, 0])
        dur = int(ns[1] - ns[0])
        out.append(
            f"{inc.get('label', 'unknown')} seen on {cams}; {len(inc.get('evidence_ids', []))} evidence event(s); "
            f"window {dur} seconds"
        )
    return out


if __name__ == "__main__":
    events = json.load(open(sys.argv[1]))
    incidents = correlate(events)
    print(json.dumps({"incidents": incidents, "summaries": summarize(incidents)}, indent=2))
    for inc in incidents:
        print(f"schema {inc['incident_id']}: {'VALID' if not validate(inc) else validate(inc)}")
