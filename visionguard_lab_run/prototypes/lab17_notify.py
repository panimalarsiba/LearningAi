#!/usr/bin/env python3
"""Lab 17 prototype: rule filter -> cooldown dedup -> audit row.

Input is a JSON list of Frigate-style event messages (synthetic in the lab).
Positive case: person in dock at night -> exactly one notification for 5 replays.
Negative cases: daytime event, wrong label, wrong camera, different key window.
"""
import json
import sqlite3
import sys
import uuid

RULES = {
    "cameras": {"dock", "fence"},
    "labels": {"person"},
    "start_hour": 18,
    "end_hour": 7,
}
COOLDOWN_SECONDS = 60
LIVENESS_COOLDOWN_SECONDS = 300
OFFLINE_PAYLOADS = {"offline", "off"}



def is_liveness(ev: dict) -> bool:
    return (ev.get("label") == "offline" or str(ev.get("payload", "")).strip() == "offline")


def liveness_alerts(stats: dict) -> list[dict]:
    """Alert once per dead camera: camera_fps at or below 0.1 for a camera that expects 5 fps."""
    alerts = []
    for cam, st in sorted(stats.get("cameras", {}).items()):
        fps = st.get("camera_fps") or 0
        expected = st.get("expected_fps") or 0
        if expected >= 5 and fps <= 0.1:
            alerts.append({"camera": cam, "reason": "camera_fps_at_or_below_0_1_with_expected_5_plus_fps", "camera_fps": fps, "expected_fps": expected})
    return alerts


def in_window(ts: int) -> bool:
    hour = (ts // 3600) % 24
    return hour >= RULES["start_hour"] or hour < RULES["end_hour"]


def key_for(ev: dict) -> str:
    return f"{ev['camera']}+{(ev.get('zones') or ['none'])[0]}+{ev['label']}"


def run(events: list[dict], db_path: str, stats: dict | None = None) -> dict:
    con = sqlite3.connect(db_path)
    con.execute(
        "CREATE TABLE IF NOT EXISTS audit (correlation_id TEXT PRIMARY KEY, key TEXT, sent_at INTEGER)"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS liveness_alerts (alert_id TEXT PRIMARY KEY, camera TEXT, reason TEXT, sent_at INTEGER)"
    )
    last: dict[str, int] = {}
    last_liveness: dict[str, int] = {}
    sent, suppressed = [], []
    liveness_sent, liveness_suppressed = [], []


    for ev in events:
        if is_liveness(ev):
            cam = ev.get("camera", "unknown")
            ts = ev.get("start_time", 0)
            if cam in last_liveness and ts - last_liveness[cam] < LIVENESS_COOLDOWN_SECONDS:
                liveness_suppressed.append((ev["id"], f"liveness cooldown: {cam}"))
                continue
            last_liveness[cam] = ts
            aid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"liveness:{cam}:{ev['id']}"))
            con.execute(
                "INSERT OR IGNORE INTO liveness_alerts VALUES (?,?,?,?)",
                (aid, cam, "offline event", ts),
            )
            liveness_sent.append((ev["id"], cam, aid))
            continue

        if ev["camera"] not in RULES["cameras"] or ev["label"] not in RULES["labels"]:
            suppressed.append((ev["id"], "rule: camera/label"))
            continue
        if not in_window(ev["start_time"]):
            suppressed.append((ev["id"], "rule: schedule"))
            continue
        k = key_for(ev)
        if k in last and ev["start_time"] - last[k] < COOLDOWN_SECONDS:
            suppressed.append((ev["id"], f"cooldown: {k}"))
            continue
        last[k] = ev["start_time"]
        cid = str(uuid.uuid5(uuid.NAMESPACE_URL, ev["id"]))
        con.execute(
            "INSERT OR IGNORE INTO audit VALUES (?,?,?)", (cid, k, ev["start_time"])
        )
        sent.append((ev["id"], cid))

    live_rows = 0
    live_stored = []
    stats_alerts = []
    if stats is not None:
        stats_alerts = liveness_alerts(stats)
        for a in stats_alerts:
            aid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"liveness-stats:{a['camera']}:{a['reason']}"))
            con.execute(
                "INSERT OR IGNORE INTO liveness_alerts VALUES (?,?,?,0)",
                (aid, a["camera"], a["reason"]),
            )
    con.commit()
    rows = con.execute("SELECT count(*) FROM audit").fetchone()[0]
    live_rows = con.execute("SELECT count(*) FROM liveness_alerts").fetchone()[0]
    live_stored = con.execute("SELECT camera, reason FROM liveness_alerts ORDER BY camera").fetchall()

    stored = con.execute(
        "SELECT correlation_id, key FROM audit ORDER BY sent_at"
    ).fetchall()
    con.close()
    return {"sent": sent, "suppressed": suppressed, "audit_rows": rows, "stored": stored, "liveness_sent": liveness_sent, "liveness_suppressed": liveness_suppressed, "liveness_rows": live_rows, "liveness_stored": live_stored, "stats_alerts": stats_alerts}


if __name__ == "__main__":
    events = json.load(open(sys.argv[1]))
    result = run(events, sys.argv[2])
    print(json.dumps(result, indent=2))
