# Frigate NVR Architecture Audit Summary (Commit: 5cbfe3b)

- **Ingestion & FFmpeg (`m05`):** Shared-memory ring buffers (`capture_frames`), throttled role status (`RoleStatus.send`), stream health monitoring (`CameraWatchdog`), hardware presets (`frigate/ffmpeg_presets.py`), and camera config models (`frigate/config/camera/`).
- **Motion, Detection & Tracking (`m06`):** Motion gating (`FrigateMotionDetector`, `ImprovedMotionDetector`), shared-memory detection dispatch (`RequestStore`, `ResponseStore`, `DetectorRunner`), and tracking/lifecycle (`TrackedObject`, `CentroidTracker`, `Norfair`, `object_processing.py`).
- **Zones, Events, Review & Storage (`m07`):** Zone/mask filtering (`zone.py`, `mask.py`), event lifecycle (`frigate/events/`), review grouping (`frigate/review/`), and recording/retention management (`frigate/record/`).
- **API, Database, Comms & Web UI (`m08`):** FastAPI routers (`frigate/api/`), database models and migrations (`frigate/models.py`, `migrations/001`–`017`), internal/external dispatch (`dispatcher.py`, `mqtt.py`, `ws.py`, `webpush.py`), and React/TypeScript frontend (`web/src/`).
- **Config, Auth & Runtime (`m09`):** Root and camera configuration models (`frigate/config/`), authentication/JWT/rate-limiting (`frigate/api/auth.py`, `media_auth.py`), and multi-target Docker/build layout (`docker/`, `docker-compose.yml`, `Makefile`, `pyproject.toml`).
