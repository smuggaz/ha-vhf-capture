#!/usr/bin/env bash

CONFIG_PATH=/data/options.json

# Read log_level safely first
LOG_LEVEL=$(jq -r '.log_level // "info"' "$CONFIG_PATH" 2>/dev/null || echo "debug")

if [[ "$LOG_LEVEL" == "debug" ]]; then
  echo "=== DEBUG MODE ENABLED ==="
  echo "Raw /data/options.json:"
  cat "$CONFIG_PATH" || echo "Could not read $CONFIG_PATH"
  echo ""
  set -x
fi

FREQ=$(jq -r '.frequency // "156.800M"' "$CONFIG_PATH" 2>/dev/null || echo "156.800M")
GAIN=$(jq -r '.gain // 35' "$CONFIG_PATH" 2>/dev/null || echo 35)
SQUELCH=$(jq -r '.squelch // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)
MAX_CLIPS=$(jq -r '.max_clips // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)
WHISPER_HOST=$(jq -r '.whisper_host // "core-whisper"' "$CONFIG_PATH" 2>/dev/null || echo "core-whisper")
WHISPER_PORT=$(jq -r '.whisper_port // 10300' "$CONFIG_PATH" 2>/dev/null || echo 10300)
MQTT_TOPIC=$(jq -r '.mqtt_topic // "sdr/vhf_ch16/transcript"' "$CONFIG_PATH" 2>/dev/null || echo "sdr/vhf_ch16/transcript")

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

echo "Starting VHF capture on $FREQ (Gain: $GAIN, Squelch: $SQUELCH, Max clips: $MAX_CLIPS, Log level: $LOG_LEVEL)..."

inotifywait -m -e close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == *.wav ]]; then
    SIZE=$(du -h "$OUT_DIR/$FILE" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"
    if [[ -f /transcribe.py ]]; then
      python3 /transcribe.py "$OUT_DIR/$FILE" "$WHISPER_HOST" "$WHISPER_PORT" "$MQTT_TOPIC" "$LOG_LEVEL" \
        || echo "WARNING: Transcription failed for $FILE"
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
