#!/usr/bin/env bash
# visionguard-frigate-setup.sh
# Converted from the asciinema recording "inventree-day1 (1).cast".
# (The file name says inventree, but the steps are the VisionGuard Frigate
#  host setup. They match the install list in visionguard_lab_run/REPORT.md.)
# The recording stops at 10:14, in the middle of an ffmpeg reinstall.
# It only prepares the host tools. Steps 8-13 add the Frigate start,
# from the Frigate docs in visionguard_lab_run/src/frigate-5cbfe3b.
#
# Run with:  bash visionguard-frigate-setup.sh
# For a different folder:  FRIGATE_DIR=/opt/frigate bash visionguard-frigate-setup.sh
# Tested for: Ubuntu 24.04 (noble), as in the recording.

# Where the Frigate config and media files go.
FRIGATE_DIR="${FRIGATE_DIR:-$HOME/frigate}"

# --- Step 1 (0:69): install the tools Frigate needs --------------------------
# In the recording this failed with a dpkg conflict:
# "trying to overwrite /usr/libexec/docker/cli-plugins/docker-compose,
#  which is also in package moby-compose".
sudo apt update
sudo apt install -y docker.io docker-compose-v2 ffmpeg mosquitto-clients git sqlite3

# --- Step 2 (6:08): check the tools ----------------------------------------
docker --version && docker compose version && ffmpeg -version | head -n 1 && mosquitto_sub --help | head -n 2

# --- Step 3 (6:08): make sure the Docker daemon runs -----------------------
sudo service docker status || sudo service docker start
docker ps

# --- Step 4 (7:27): repair the broken package state ------------------------
sudo dpkg --configure -a

# --- Step 5 (10:04): remove the package that blocks docker-compose-v2 ------
sudo apt remove -y moby-compose
sudo apt install -f -y

# --- Step 6 (10:04): reinstall ffmpeg and libblas3 -------------------------
# The recording ends here, at 29% of the ffmpeg download.
sudo apt install --reinstall -y libblas3 ffmpeg
sudo ldconfig

# --- Step 7 (10:04): final ffmpeg check -----------------------------------
ffmpeg -version | head -n 1

# ============================================================================
# Frigate start. The recording has no Frigate steps, so these come from the
# Frigate docs and the default config in the source.
# ============================================================================

# --- Step 8: make the folders ---------------------------------------------
mkdir -p "$FRIGATE_DIR/config" "$FRIGATE_DIR/media" \
  "$FRIGATE_DIR/mosquitto/config" "$FRIGATE_DIR/mosquitto/data" "$FRIGATE_DIR/mosquitto/log"

# --- Step 9: write the Frigate config -------------------------------------
# There is no camera yet. The dummy camera is disabled, as in the Frigate docs.
# Add your camera with the setup wizard in the web UI, or edit this file.
cat > "$FRIGATE_DIR/config/config.yml" <<'YAML'
mqtt:
  enabled: true
  host: mosquitto

cameras:
  dummy_camera:
    enabled: false
    ffmpeg:
      inputs:
        - path: rtsp://127.0.0.1:554/rtsp
          roles:
            - detect
YAML

# --- Step 10: write the MQTT broker config --------------------------------
# Frigate uses MQTT for events. Local use only, so anonymous access is on.
cat > "$FRIGATE_DIR/mosquitto/config/mosquitto.conf" <<'CONF'
listener 1883
allow_anonymous true
CONF

# --- Step 11: write the compose file --------------------------------------
cat > "$FRIGATE_DIR/docker-compose.yml" <<'YAML'
services:
  mosquitto:
    container_name: mosquitto
    image: eclipse-mosquitto:2
    restart: unless-stopped
    ports:
      - "1883:1883"
    volumes:
      - ./mosquitto/config:/mosquitto/config:ro
      - ./mosquitto/data:/mosquitto/data
      - ./mosquitto/log:/mosquitto/log

  frigate:
    container_name: frigate
    image: ghcr.io/blakeblackshear/frigate:stable
    restart: unless-stopped
    stop_grace_period: 30s
    depends_on:
      - mosquitto
    shm_size: "256mb" # raise this for more or bigger cameras
    volumes:
      - /etc/localtime:/etc/localtime:ro
      - ./config:/config
      - ./media:/media/frigate
      - type: tmpfs
        target: /tmp/cache
        tmpfs:
          size: 1000000000
    ports:
      - "8971:8971"
      - "8554:8554"
      - "8555:8555/tcp"
      - "8555:8555/udp"
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
YAML

# --- Check: can this user talk to Docker? ----------------------------------
# The docker group is only read at login. After "usermod -aG docker", the
# change works after a log out and log in. Without this check the next steps
# print long, confusing "permission denied" errors.
if ! docker info >/dev/null 2>&1; then
  echo
  echo "STOP: this user cannot use Docker yet."
  echo "The files are written in $FRIGATE_DIR."
  if id -nG "$USER" | grep -qw docker; then
    echo "Your user is in the docker group, but this login session does not use it."
    echo "Fix: log out and log in again, then run this script again."
  else
    echo "Fix: run  sudo usermod -aG docker $USER  then log out and log in again."
  fi
  exit 1
fi

# --- Step 12: validate and start -------------------------------------------
# The Frigate image is about 1 GB. The first start takes a while.
cd "$FRIGATE_DIR"
docker compose config --quiet
docker compose pull
docker compose up -d

# --- Step 13: show the result ---------------------------------------------
sleep 5
docker compose ps
echo
echo "Open http://localhost:8971 and make the admin login."
echo "Then add a camera in the setup wizard."
