#!/usr/bin/env python3
"""Verifier #4 (Lab 21): replay -> event -> verdict.

Runs against the live Frigate lab stack over the internal API (port 5000).
Positive: a person event with zone dock_person must appear on lab_cam.
Negative: no person event may appear on neg_cam (testsrc clip).
API and SQLite must agree. Emits a JSON verdict to evidence/verifier_04/.
"""
import json
import os
import sqlite3
import subprocess
import sys
import time

EVID = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evidence", "verifier_04")
os.makedirs(EVID, exist_ok=True)
WINDOW_S = 40


def api(path):
    out = subprocess.check_output(
        ["docker", "exec", "frigate", "curl", "-s", f"http://127.0.0.1:5000{path}"],
        text=True,
    )
    return json.loads(out)


def db_events():
    script = (
        "import sqlite3,json,sys;"
        "c=sqlite3.connect('/config/frigate.db');"
        "rows=c.execute('SELECT id,camera,label,zones FROM event ORDER BY start_time DESC LIMIT 20');"
        "print(json.dumps([{'id':r[0],'camera':r[1],'label':r[2],'zones':json.loads(r[3])} for r in rows]))"
    )
    out = subprocess.check_output(["docker", "exec", "frigate", "python3", "-c", script], text=True)
    return json.loads(out)


def main():
    started = time.time()
    seen_before = {e["id"] for e in api("/api/events?limit=100")}
    print(f"polling {WINDOW_S}s for new events ...")
    deadline = started + WINDOW_S
    positive = None
    while time.time() < deadline:
        for e in api("/api/events?limit=100"):
            if e["id"] in seen_before:
                continue
            if e["camera"] == "lab_cam" and e["label"] == "person" and "dock_person" in (e.get("zones") or []):
                positive = e
                break
        if positive:
            break
        time.sleep(3)

    negative_hits = [
        e for e in api("/api/events?limit=100")
        if e["id"] not in seen_before and e["camera"] == "neg_cam" and e["label"] == "person"
    ]

    db = db_events()
    db_row = next((r for r in db if positive and r["id"] == positive["id"]), None)
    api_db_agree = bool(db_row and db_row["camera"] == positive["camera"] and db_row["label"] == positive["label"])

    verdict = {
        "verifier": "verifier_04_detection",
        "passed": bool(positive) and api_db_agree and not negative_hits,
        "positive": {
            "event_id": positive["id"] if positive else None,
            "camera": positive["camera"] if positive else None,
            "label": positive["label"] if positive else None,
            "zones": positive.get("zones") if positive else None,
        },
        "api_db_agree": api_db_agree,
        "negative": {"neg_cam_person_events": len(negative_hits)},
        "evidence_files": [
            "evidence/lab21/verifier_04.json",
        ],
        "window_s": WINDOW_S,
    }
    out = os.path.join(EVID, f"{int(started)}.json")
    with open(out, "w") as f:
        json.dump(verdict, f, indent=2)
    print(json.dumps(verdict, indent=2))
    return 0 if verdict["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
