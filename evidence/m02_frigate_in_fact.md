# Frigate in Fact (Commit: 5cbfe3b)

## 12 Native Capabilities
1. RTSP & FFmpeg video ingestion — `frigate/video/ffmpeg.py`, `frigate/ffmpeg_presets.py`
2. Motion detection gate — `frigate/motion/frigate_motion.py`, `frigate/motion/improved_motion.py`
3. Swappable object detection backends — `frigate/object_detection/base.py`, `frigate/detectors/plugins/`
4. Object tracking & stationarity — `frigate/track/norfair_tracker.py`, `frigate/track/centroid_tracker.py`, `frigate/track/stationary_classifier.py`
5. Zones & masks configuration — `frigate/config/camera/zone.py`, `frigate/config/camera/mask.py`
6. Recording, snapshots & clip exports — `frigate/record/`, `frigate/events/maintainer.py`, `frigate/api/export.py`
7. Review items & severity — `frigate/review/`, `frigate/models.py`
8. SQLite database & migrations — `frigate/models.py`, `migrations/`
9. REST API & WebSocket push — `frigate/api/`, `frigate/comms/ws.py`
10. Authenticated edge & internal port split — `docs/docs/frigate/installation.md` (port `8971` authenticated, port `5000` internal)
11. MQTT integration & availability topic — `frigate/comms/mqtt.py`, `frigate/comms/dispatcher.py`
12. Native web-push, GenAI & semantic search — `frigate/comms/webpush.py`, `frigate/genai/`, `frigate/embeddings/`

## 3 "Not Native" Capabilities (VisionGuard Layer-3 Scope)
1. Enterprise escalation channels (such as SMS/voice/on-call routing) and incident state/SLA management
2. Cross-camera incident correlation and automated deduplication/cooldown policies
3. Centralized multi-site compliance/incident reporting and config-diff auditing
