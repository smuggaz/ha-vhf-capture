#!/usr/bin/env bash
set -e

CONFIG_PATH=/data/options.json
FREQ=$(jq --raw-output '.frequency' "$CONFIG_PATH")
GAIN=$(jq --raw-output '.gain' "$CONFIG_PATH")
SQUELCH=$(jq --raw-output '.squelch' "$CONFIG_PATH")
MAX_CLIPS=$(jq --raw-output '.max_clips' "$CONFIG_PATH")

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

echo "Starting VHF capture on $FREQ (Gain: $GAIN, Squelch: $SQUELCH, Max clips: $MAX_CLIPS)..."

# Log every newly finished recording in real time
inotifywait -m -e close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == *.wav ]]; then
    SIZE=$(du -h "$OUT_DIR/$FILE" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"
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
