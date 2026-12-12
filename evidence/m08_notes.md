# Module 08 Notes — API, Database, Communications & Web UI (Commit: 5cbfe3b)

- **API Surface (`frigate/api/`):** FastAPI routers expose events, reviews, recordings, media streaming/auth, exports, cameras, search, chat, and auth (`app.py`, `fastapi_app.py`, `event.py`, `review.py`, `record.py`, `media.py`).
- **Persistence & Schema (`frigate/models.py`, `migrations/`):** Core tables/models include `Event`, `Recordings`, `ReviewSegment`, `UserReviewStatus`, `Timeline`, `Previews`, `RecordingsToDelete`, `Export`, `User`, and `Trigger`, versioned across migrations `001`–`017`.
- **Internal & External Comms (`frigate/comms/`):** `dispatcher.py`, `inter_process.py`, and `zmq_proxy.py` coordinate cross-process state and updaters (`events_updater.py`, `review_updater.py`, `recordings_updater.py`), while `mqtt.py`, `ws.py`, and `webpush.py` broadcast updates outward.
- **Frontend (`web/src/`):** React + TypeScript application structured around `App.tsx`, `pages/`, `views/`, `components/`, `api/`, `context/`, and `hooks/`.
