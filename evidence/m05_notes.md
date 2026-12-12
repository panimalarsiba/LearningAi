# Module 05 Notes — Video Ingestion, FFmpeg & Camera Pipelines (Commit: 5cbfe3b)

- **Shared-Memory Frame Capture (`capture_frames`):** Reads `frame_size` bytes into `frame_buffer` via `readinto`, zeros `frame_times[frame_index]` during read, sets the timestamp on completion, pushes `(frame_name, timestamp)` non-blockingly to `frame_queue` (counting `skipped_eps` on `queue.Full`), and wraps `frame_index` modulo `shm_frame_count`.
- **Role Status Throttling (`RoleStatus.send`):** Publishes status only when the value changes or `resend_interval` elapses.
- **Watchdog & Stream Recovery (`CameraWatchdog`):** Monitors frame timeouts (`_no_frames_received`, default `20s`), recording segment staleness (`_stream_staleness`), grace windows (`_grant_restart_grace`, `record_enable_time`), and restarts FFmpeg (`reset_capture_thread` with `30s` terminate-to-kill timeout and `3600s` rolling reconnect count).
- **Presets & Camera Config:** `frigate/ffmpeg_presets.py` parses decode/scale/encode/input/record presets (VAAPI, QSV, NVENC/CUDA, RKMPP, Vulkan, AMF), paired with `frigate/config/camera/`.
