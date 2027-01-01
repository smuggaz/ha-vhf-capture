#!/usr/bin/env bash

CONFIG_PATH=/data/options.json
MODE=$(jq -r '.mode // "scan"' "$CONFIG_PATH" 2>/dev/null || echo "scan")
LOG_LEVEL=$(jq -r '.log_level // "info"' "$CONFIG_PATH" 2>/dev/null || echo "info")

if [[ "$LOG_LEVEL" == "debug" ]]; then
  echo "=== DEBUG MODE ENABLED (Mode: $MODE) ==="
  cat "$CONFIG_PATH"
  echo ""
fi

if [[ "$MODE" == "scan" ]]; then
  exec python3 /scanner.py
fi

GAIN=$(jq -r '.gain // 35' "$CONFIG_PATH" 2>/dev/null || echo 35)
SQUELCH=$(jq -r '.squelch // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)
MAX_CLIPS=$(jq -r '.max_clips // 50' "$CONFIG_PATH" 2>/dev/null || echo 50)

OUT_DIR="/share/vhf_clips"
mkdir -p "$OUT_DIR"

# Build /etc/rtl_airband.conf from capture_frequencies list
python3 - << 'EOF'
import json

with open("/data/options.json") as f:
    opts = json.load(f)

raw_freqs = opts.get("capture_frequencies") or ["156.800M"]
voice_only = bool(opts.get("voice_only", True))
data_freqs = {156.525, 161.975, 162.025}

freqs_mhz = []
for item in raw_freqs:
    val = float(str(item).upper().replace("M", "").strip())
    if voice_only and round(val, 3) in data_freqs:
        print(f"Skipping non-audible data channel {val:.3f} MHz (voice_only=true)")
        continue
    freqs_mhz.append(val)

if not freqs_mhz:
    freqs_mhz = [156.800]

center = round((min(freqs_mhz) + max(freqs_mhz)) / 2.0, 4)
span = max(freqs_mhz) - min(freqs_mhz)
if span > 2.2:
    print(f"WARNING: Selected frequencies span {span:.2f} MHz (exceeds 2.4 MHz single-dongle bandwidth).")

channels_cfg = []
for f_mhz in freqs_mhz:
    tag = f"{f_mhz:.3f}".replace(".", "_")
    channels_cfg.append(f"""
    {{
      freq = {f_mhz:.4f};
      modulation = "nfm";
      outputs = (
        {{
          type = "file";
          directory = "/share/vhf_clips";
          filename_template = "vhf_{tag}";
          continuous = false;
          split_on_transmission = true;
          include_freq = false;
        }}
      );
    }}""")

conf = f"""
devices:
({{
  type = "rtlsdr";
  index = 0;
  gain = {opts.get("gain", 35)};
  centerfreq = {center};
  sample_rate = 2.4;
  channels:
  ({",".join(channels_cfg)}
  );
}});
"""
with open("/etc/rtl_airband.conf", "w") as out:
    out.write(conf)
print(f"Configured rtl_airband center={center} MHz for channels: {[round(x, 3) for x in freqs_mhz]}")
EOF

inotifywait -m -e close_write --format '%f' "$OUT_DIR" | while read -r FILE; do
  if [[ "$FILE" == *.wav ]]; then
    SIZE=$(du -h "$OUT_DIR/$FILE" | cut -f1)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Recorded clip: $FILE ($SIZE)"
    python3 /transcribe.py "$OUT_DIR/$FILE" || echo "WARNING: Transcription failed for $FILE"
    ls -1t "$OUT_DIR"/*.wav 2>/dev/null | tail -n +$((MAX_CLIPS + 1)) | xargs -r rm -f
  fi
done &

exec rtl_airband -f -e -c /etc/rtl_airband.conf
