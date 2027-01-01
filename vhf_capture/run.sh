#!/usr/bin/env bash
set -e

CONFIG_PATH=/data/options.json
FREQ=$(jq --raw-output '.frequency' "$CONFIG_PATH")
GAIN=$(jq --raw-output '.gain' "$CONFIG_PATH")
SQUELCH=$(jq --raw-output '.squelch' "$CONFIG_PATH")
MAX_CLIPS=$(jq --raw-output '.max_clips' "$CONFIG_PATH")
WHISPER_ENABLED=$(jq --raw-output '.whisper_enabled' "$CONFIG_PATH")
WHISPER_HOST=$(jq --raw-output '.whisper_host' "$CONFIG_PATH")
WHISPER_PORT=$(jq --raw-output '.whisper_port' "$CONFIG_PATH")
MQTT_TOPIC=$(jq --raw-output '.mqtt_topic' "$CONFIG_PATH")

# Fetch MQTT connection details automatically from Home Assistant Supervisor
MQTT_INFO=$(curl -s -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://supervisor/services/mqtt)
MQTT_HOST=$(echo "$MQTT_INFO" | jq -r '.data.host // empty')
MQTT_PORT=$(echo "$MQTT_INFO" | jq -r '.data.port // 1883')
MQTT_USER=$(echo "$MQTT_INFO" | jq -r '.data.username // empty')
MQTT_PASS=$(echo "$MQTT_INFO" | jq -r '.data.password // empty')

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

echo "Starting VHF capture on $FREQ (Gain: $GAIN, Squelch: $SQUELCH, Whisper: $WHISPER_ENABLED)..."

inotifywait -m -e close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == *.wav ]]; then
    FILEPATH="$OUT_DIR/$FILE"
    SIZE=$(du -h "$FILEPATH" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"

    if [[ "$WHISPER_ENABLED" == "true" ]]; then
      TEXT=$(python3 /transcribe.py "$FILEPATH" "$WHISPER_HOST" "$WHISPER_PORT" 2>/dev/null || true)
      if [[ -n "$TEXT" ]]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Transcript: $TEXT"
        if [[ -n "$MQTT_HOST" ]]; then
          mosquitto_pub -h "$MQTT_HOST" -p "$MQTT_PORT" -u "$MQTT_USER" -P "$MQTT_PASS" \
            -t "$MQTT_TOPIC" -m "$TEXT" -r
        fi
      else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] No speech detected in $FILE"
      fi
    fi

    ls -1t "$OUT_DIR"/*.wav 2>/dev/null | tail -n +$((MAX_CLIPS + 1)) | xargs -r rm -f
  fi
done &

while true; do
  rtl_fm -f "$FREQ" -M fm -s 16k -g "$GAIN" -l "$SQUELCH" - \
    | sox -t raw -r 16000 -e signed -b 16 -c 1 - \
      "$OUT_DIR/ch16_%Y%m%d_%H%M%S.wav" \
      silence 1 0.2 1% 1 2.0 1% : newfile : restart
  sleep 2
done
