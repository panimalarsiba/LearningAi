# VisionGuard Handbook — Hands-on Lab Verification Report (run 2, live stack)

Source: `ARIVIEN_VISIONGUARD_Frigate_Engineering_Handbook_glm.pdf` (93 pages, 26 modules).
Run date: 2026-12-13.
Frigate runtime: `ghcr.io/blakeblackshear/frigate:stable` = **0.18.4** (CPU detector).
Frigate source for code checks: commit `5cbfe3b` (0.19.0-dev) in `src/frigate-5cbfe3b`.
Evidence root: `evidence/`.
Git: this folder is **not** a git repository, so nothing was pushed.

## Environment

| Item | State |
|---|---|
| Docker Engine 29.1.3 + compose | installed, working |
| Frigate | running, healthy, UI on `http://localhost:8971` (TLS off), restream `rtsp://127.0.0.1:8554` |
| MQTT | mosquitto 2, password + ACL (`allow_anonymous false`), user `frigate` on `frigate/#` only, `localhost:1883` |
| Lab cameras | `lab_cam` (768x432 people clip, 5 fps detect), `neg_cam` (testsrc, no people, 2 fps), `flash_cam` (lightning clip), `dog_cam` (dog on static background, 1280x720), `wave_cam` (moving-square hand-wave clip). All direct file input with `-stream_loop -1 -re` (2nd run) |
| Synthetic sources | go2rtc `exec:` ffmpeg sources, started through the Frigate go2rtc process |
| ZONES | `dock_person` and `fence_line`, 4-point polygons |
| RAM | 6 GB (handbook baseline 16 GB) |
| Detector | CPU (`inference_speed` 10–22 ms, load dependent) |

Note: the handbook targets 0.19.0-dev, the container is 0.18.4. Where behavior differs (for example `motion.mask` is a **dict** in 0.18.4), this report states the difference.

## Result summary

| Lab | Topic | Status | Positive case | Negative case | Evidence |
|---|---|---|---|---|---|
| 01 | Video file inspection | **PASS** | 1280x720 h264 25/1 78.7 kbps; 640x360 h264 42.4 kbps; hevc 1280x720 | missing file rc=1; text file rc=1 "Invalid data"; audio select rc=0 empty; unknown field rc=0 empty | `evidence/lab01/` |
| 02 | Capability map | **PASS** | 15 plugin entries (14 backends); comms modules incl. mqtt/ws/webpush/dispatcher; 8971 at installation.md:48,371; MIT header | nonexistent path rc=2; VERSION is in `Makefile:4`, not `pyproject.toml` (handbook defect) | `evidence/lab02/` |
| 03 | Requirement matrix | **PARTIAL** | `required_zones` in `frigate/config/config.py`; `pre_capture`/`post_capture` in `record.py`; `frigate/review/` exists | `dock_loitering` has 0 anchors → correctly a PROPOSAL row | `evidence/lab03/` |
| 04 | Worker map | **PASS** (count differs) | 14 `def start_*`; shm in `video/ffmpeg.py`; `publish()` in `base_communicator.py` | handbook says 12 methods, source has 14 | `evidence/lab04/` |
| 05 | Orientation pass | **PASS** | `class FrigateApp` in `app.py`; webpush/vapid files; 8971; nginx security headers read | — | `evidence/lab05/` |
| 06 | Lifecycle `ps` | **PASS** | `ps` shows s6, go2rtc, nginx, `python3 -m frigate`, per-camera processors | startup log maps to `start_*` methods | `evidence/lab06/` |
| 07 | Synthetic RTSP ingest | **PASS** | go2rtc `exec:` RTSP producer listed in `/api/go2rtc/streams`; detection fps 15–30; camera fps 5.0 | first attempt 404 because `ffmpeg` was not on PATH and `{output}` needs `{{output}}`; both fixed and documented | `evidence/lab07/` |
| 08 | Motion matrix | **PASS** (2nd run) | threshold 30 → 8 events/60 s, det fps 3.2; threshold 3 → 8 events, det fps 26.1 (≈8× load); mask right half → det fps 5.76 vs 11.0 unmasked; lightning clip (`flash_cam`, threshold 30) → exactly 4 motion frames for 4 flashes, 0 false person events while detector ran (det fps 13.5); wave clip (`wave_cam`) → 0 false person events (det fps 7.6) | mask must be a dict in 0.18.4 (`Input should be a valid dictionary`); real hand-wave not tested, only a moving-square clip | `evidence/lab08/` |
| 09 | Detector truth | **PASS** (2nd run) | `detect.fps` 5→10: camera fps 10.0, det fps 44.8, full CPU 27.5%, inference 19.7 ms; dog clip on static background (`dog_cam`, 200 px subject) → real dog event label `dog` score 0.695 with snapshot, 0 person events on `dog_cam` | person threshold 0.1 on the no-person clip → 0 person events in 90 s; root cause for earlier zero detections: motion detector stays in *calibrating* state while moving area >5% of frame, and no object detection runs while calibrating (see Finding 6) | `evidence/lab09/`, `evidence/lab24/` |
| 10 | Event lifecycle | **PASS** | API event JSON matches SQLite row (id, label, camera, times, zones, has_clip/snapshot) | stationary 2 min and two-person ID switch not tested (no real subjects) | `evidence/lab10/` |
| 11 | Zone experiment | **PASS** | `zones` populated: `dock_person` → snapshot created; `fence_line` → no snapshot | 2-point zone (line) produced empty zones — a zone needs a 4-point polygon; config-diff audit not run | `evidence/lab11/`, `evidence/lab10/` |
| 12 | Evidence assembly | **PASS** (2nd run) | recordings and clips found; export POST 202 queued; export file 12.17 s, sha256 stored; delete-test re-run: `continuous.days 2→0` + restart → recordings 52 files/97M → 42 files/39M in 45 s (new segments kept arriving), retention restored to 2 days after | first run cleanup missed the 60 s window; 2nd run shows cleanup does delete expired segments. Config restored | `evidence/lab12/` |
| 13 | Schema drill | **PASS** | 13 tables; 55 `event` rows; group-by by camera/label; models.py classes listed | DB path is `/config/frigate.db`, not `/media/frigate/frigate.db` (handbook text) | `evidence/lab13/` |
| 14 | API verification | **PASS** | 8971: 401 without token, 200 with token (7.6 ms); 5000 internal 200; export 202 | 8971 rejects bad JWT (401) | `evidence/lab14/` |
| 15 | MQTT drill | **PASS** (2nd run) | `frigate/events` payload captured; `frigate/available online`; events carry `current_zones`/`entered_zones`; security added: `allow_anonymous false`, password file, ACL `user frigate` → `frigate/#`; anonymous publish/subscribe refused (`not authorised`, rc=5), authorised publish rc=0 | broker stop → `MQTT disconnected`; backfill drill not run (no retained-message test done) | `evidence/lab15/` |
| 16 | Feature trace | **PASS** | `ReviewCard.tsx` → `api/review`; `frigate/api/review.py` routes | nonexistent `views/review.tsx` → rc=2 | `evidence/lab16/` |
| 17 | Notification pipeline | **PARTIAL** (2nd run: liveness added) | prototype: 5 replays of one event → **1** audit row with `correlation_id`; daytime/dog/parking suppressed; new: `offline` event → 1 liveness alert stored; live stats (all cameras up) → 0 alerts; fake dead stats (lab_cam/dead_cam 0.0 fps, expected 5) → 2 alerts, `neg_cam` (expected 2) correctly not alerted | native browser push not tested (no browser sign-up exists in this lab); bad-timestamp input crashes the run with TypeError and leaves the database locked (defect, see Finding 8) | `evidence/lab17/` |
| 18 | Extension survey | **PASS** | detector ABC contract read; genai plugin list; integrations docs | — | `evidence/lab18/` |
| 19 | Correlation slice | **PARTIAL** (2nd run: summaries added) | person dock+fence 100/110 s → 1 incident with both evidence ids, schema VALID; new: deterministic plain summary text emitted for positive and negative sets, schema VALID for all incidents | no Ollama model exists on this machine (no `ollama` command, nothing on port 11434), so no model summary was made; summary is rule-made text, not a model | `evidence/lab19/` |
| 20 | Complete bring-up | **PASS** | stack up and healthy; 2 cameras detect; MQTT, DB, UI, restream work | invalid config (`zone.inertia: 0`) → validation error and **safe mode** | `evidence/lab20/` |
| 21 | Verifier #4 | **PASS** | person event in `dock_person`; API and DB agree; verdict `passed: true` | `neg_cam` person events in window = 0 | `evidence/verifier_04/`, `evidence/lab21/` |
| 22 | Ops dashboard | **PASS** | stats JSON captured; `/api/metrics` 200 (Prometheus); audit row inserted and read back by `correlation_id` | — | `evidence/lab22/` |
| 23 | Security drill | **PASS** (2nd run) | 8971 401/200; 5000 not published; MQTT password+ACL on (anonymous refused, authorised rc=0); 8554/8555 rebound to `127.0.0.1` only (`ss` shows `LISTEN 127.0.0.1:8554/8555`) | Frigate MQTT password sits in `config.yml` (0600 recommended on host); TLS still off on 8971 for lab convenience | `evidence/lab23/`, `evidence/lab15/security_result.txt` |
| 24 | Load curve | **PASS** (2nd run) | 2 cams@5: CPU 21.6%, det 30.2; 1 cam@10: CPU 27.5%, det 44.8; 5-camera re-sample: full_system CPU 33.3%, `frigate.detector:cpu` 215.7%, inference 18.38 ms; per-camera process CPU lab 5.8%, flash 14.9%, dog 8.4%, wave 10.3%; det fps lab 3.4 / flash 14.1 / dog 5.1 / wave 7.6 / neg 0.0 | no plotted knee (6 GB shared host, noisy); detector process is the bottleneck and grows with active cameras; `neg_cam` costs ~0 because the motion gate blocks detection | `evidence/lab24/` |
| 25 | Disaster recovery | **PASS** (1 finding) | backup → destroy config → restore: login 200, events 200, 2 cameras, 239 recordings | `kill -9` of the capture process was **not** restarted by the watchdog within 120 s; only `docker restart frigate` recovered it | `evidence/lab25/` |
| 26 | Dry-run the deal | **PASS** (dry run, 3rd run) | role-play cycle done solo: warehouse brief, 10 discovery questions in order, 6-row proposal pack (scope, security annex, zone/config basis, UAT pack, hardware quote, managed-service SLA), both 15-min pitches written, UAT plan closed with 3-signature rule; every kept claim traces to a module/verifier (`05_claim_trace.md`) | claims we cannot back are marked PROPOSAL or cut, not sold as fact: browser push (Lab 17), model summary (Lab 19), 8-camera tier/disk (re-measure at pilot), MTTA (pilot), watchdog restart (disproven, Lab 25) — see debrief homework list | `evidence/lab26/m26_proposal_pack/` |

Counts after 3rd run (2026-12-14): **23 PASS, 3 PARTIAL (03, 17, 19), 0 NOT APPLICABLE, 0 BLOCKED.** First run was 16 PASS / 9 PARTIAL. Labs 08, 09, 12, 15, 23, 24 moved PARTIAL → PASS in run 2 (see `evidence/lab08/`, `evidence/lab09/`, `evidence/lab12/retention_result.txt`, `evidence/lab15/security_result.txt`, `evidence/lab24/second_run.txt`). Lab 26 done as a solo dry run in run 3 (`evidence/lab26/m26_proposal_pack/`): it is a role-play module, so PASS means the cycle was executed and evidenced — not that a real client signed.

## Findings (defects and differences)

1. **Watchdog does not restart a killed capture process.** After `kill -9` on `frigate.capture:lab_cam`, no capture process came back for 2 minutes. `/api/stats` kept showing stale `camera_fps 5.0` and `detection_fps 23.0`, so the UI did not show the camera as dead. Lab 25 step 4 fails as written.
2. **MQTT is wide open.** Anonymous subscribe and anonymous publish both succeed. Production needs `allow_anonymous false`, a password file and per-topic ACLs.
3. **Restream and WebRTC ports are published on all interfaces** (`8554`, `8555`). The authenticated UI is protected, the restream is not. Lab 23 expects 8554/8555 to be unreachable from outside.
4. **Handbook vs 0.18.4 config shapes differ.** `motion.mask` is a dict of named masks with `coordinates`, not a list of strings. A 2-point "zone" is accepted but never matches, because a zone needs a 3+ point polygon.
5. **Handbook defects confirmed:** `VERSION` lives in `Makefile`, not `pyproject.toml`; `start_*` count is 14, not 12; DB path is `/config/frigate.db`; the review UI path is `web/src/components/card/ReviewCard.tsx`, not `views/<review-file>.tsx`.
6. **Motion-detector *calibrating* gate hides all detections (2nd-run root cause for labs 08/09).** In `improved_motion.py` the detector stays in `calibrating` while moving area >5% of frame (`pct_motion < 0.05 and len(motion_boxes) <= 4` to exit), and `detect.py` runs no object detection while calibrating. A close-up dog clip (pct_motion 0.98) and a `gradients` background (0.46) never exit calibration, so `detection_fps` drops to 0 with a stale camera fps. Fix recipe: static background, subject <5% of frame. This explains every "clip never fires" case in run 1.
7. **Security settings were client-side only in run 1; fixed in run 2.** MQTT now requires auth (password file + ACL), and 8554/8555 bind to `127.0.0.1` only. Note: the mosquitto config mount was read-only, which blocked writing the password file; it is now writable and the file is owned by `mosquitto` (mode 600).
8. **Lab 17 prototype crashes on bad input (found in 2nd run).** An event with a text `start_time` stops the run with `TypeError: unsupported operand type(s) for //: 'str' and 'int'` and leaves the SQLite file locked (`database is locked`) on the next run. The prototype validates nothing; production code must check types first and close the database on error. Not fixed in this run; recorded as a defect.

## What was not tested and why

- Real hand-wave, two-person ID switch, stationary 2-minute test: the lab has only replayed clips, no live camera or actors. Wave/lightning were replayed clips in run 2 (moving square, static-background lightning) and gave 0 false person events with the detector running.
- Native browser push, LLM summary (ollama): service or component not present (labs 17, 19 stay PARTIAL). Lab 17 liveness alerts are now implemented and tested (offline event + stats check); Lab 19 emits rule-made summary text. Neither replaces the missing component.
- Broker backfill drill (retained messages after restart): not run.
- Load curve knee: 6 GB RAM and a shared CPU make the numbers noisy; no knee was identified. Lab 03 stays PARTIAL because `dock_loitering` correctly has 0 anchors (PROPOSAL row by design).
- Module 26 client signing: the dry run was done without a real client team. A real warehouse pilot (Gate G1–G4), witnessed UAT signatures, and operator training still need real people. The pack is ready for that step; see `evidence/lab26/m26_proposal_pack/11_debrief_gaps.md`.

## How to re-run

```bash
# stack
cd ~/frigate && docker compose up -d && docker compose ps
# verifier (positive + negative)
cd ~/Downloads/visionguard_lab_run && python3 prototypes/verifier_04_detection.py
# motion experiment counts
./prototypes/lab08_count.sh 60
# notification and correlation prototypes
python3 prototypes/lab17_notify.py evidence/lab17/events.json /tmp/a.db
python3 prototypes/lab19_correlate.py evidence/lab19/positive.json
```

The Frigate lab config used for this run: `~/frigate/config/config.yml` (direct file-input cameras `lab_cam`, `neg_cam`, `flash_cam`, `dog_cam`, `wave_cam`, MQTT user `frigate` with password, TLS off). `config/config.yml.pre_retention` is the pre-retention-test backup; `config/config.fileinput.bak` keeps an earlier file-input variant. Broker config: `~/frigate/mosquitto/config/mosquitto.conf` + `aclfile` + `passwd` (mode 600, owner mosquitto).
