#!/usr/bin/env bash

CONFIG_PATH=/data/options.json
MODE=$(jq -r '.mode // "capture"' "$CONFIG_PATH" 2>/dev/null || echo "capture")
LOG_LEVEL=$(jq -r '.log_level // "info"' "$CONFIG_PATH" 2>/dev/null || echo "info")

if [[ "$LOG_LEVEL" == "debug" ]]; then
  echo "=== DEBUG MODE ENABLED (Mode: $MODE) ==="
  cat "$CONFIG_PATH"
  echo ""
fi

if [[ "$MODE" == "scan" ]]; then
  exec python3 /scanner.py
fi

FREQ=$(jq -r '.frequency // "156.800M"' "$CONFIG_PATH" 2>/dev/null || echo "156.800M")
GAIN=$(jq -r '.gain // 35' "$CONFIG_PATH" 2>/dev/null || echo 35)
SQUELCH=$(jq -r '.squelch // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)
MAX_CLIPS=$(jq -r '.max_clips // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

echo "Starting VHF capture on $FREQ (Gain: $GAIN, Squelch: $SQUELCH, Max clips: $MAX_CLIPS)..."

inotifywait -m -e close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == *.wav ]]; then
    SIZE=$(du -h "$OUT_DIR/$FILE" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"
    python3 /transcribe.py "$OUT_DIR/$FILE" || echo "WARNING: Transcription failed for $FILE"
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
