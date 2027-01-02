#!/usr/bin/env bash

CONFIG_PATH=/data/options.json
MODE=$(jq -r '.mode // "scan"' "$CONFIG_PATH" 2>/dev/null || echo "scan")
LOG_LEVEL=$(jq -r '.log_level // "info"' "$CONFIG_PATH" 2>/dev/null || echo "info")
MAX_CLIPS=$(jq -r '.max_clips // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)

if [[ "$LOG_LEVEL" == "debug" ]]; then
  echo "=== DEBUG MODE ENABLED (Mode: $MODE) ==="
  cat "$CONFIG_PATH"
  echo ""
fi

if [[ "$MODE" == "scan" ]]; then
  exec python3 /scanner.py
fi

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

inotifywait -m -e moved_to,close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == vhf_*.wav ]]; then
    SIZE=$(du -h "$OUT_DIR/$FILE" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"
    python3 /transcribe.py "$OUT_DIR/$FILE" || echo "WARNING: Transcription failed for $FILE"
    ls -1t "$OUT_DIR"/vhf_*.wav 2>/dev/null | tail -n +$((MAX_CLIPS + 1)) | xargs -r rm -f
  fi
done &

exec python3 /multichannel_capture.py
