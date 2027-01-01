#!/usr/bin/env python3
import json
import statistics
import subprocess
import time
import paho.mqtt.client as mqtt

with open("/data/options.json", "r", encoding="utf-8") as f:
    OPTS = json.load(f)

GAIN = str(OPTS.get("gain", 35))
THRESHOLD_DB = float(OPTS.get("scan_threshold_db", 8.0))
VOICE_ONLY = bool(OPTS.get("voice_only", True))
MQTT_HOST = OPTS.get("mqtt_host", "core-mosquitto")
MQTT_PORT = int(OPTS.get("mqtt_port", 1883))
MQTT_USER = OPTS.get("mqtt_user") or None
MQTT_PASS = OPTS.get("mqtt_password") or None
SCAN_TOPIC = OPTS.get("scan_topic", "sdr/vhf_marine/activity")
LOG_LEVEL = OPTS.get("log_level", "info")

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
if MQTT_USER:
    mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Connected to {MQTT_HOST}:{MQTT_PORT} (rc={reason_code})", flush=True)

mqtt_client.on_connect = on_connect

def ensure_mqtt():
    if not mqtt_client.is_connected():
        try:
            mqtt_client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
            mqtt_client.loop_start()
        except Exception as exc:
            print(f"[WARNING] MQTT connect failed ({MQTT_HOST}:{MQTT_PORT}): {exc}", flush=True)

# (Label, is_voice)
MARINE_CHANNELS = {
    156.050: ("Ch 01 (Port/Duplex)", True),
    156.100: ("Ch 02 (Port/Duplex)", True),
    156.150: ("Ch 03 (Port/Duplex)", True),
    156.200: ("Ch 04 (Port/Duplex)", True),
    156.250: ("Ch 05 (Port Ops)", True),
    156.300: ("Ch 06 (Ship-to-Ship / SAR)", True),
    156.350: ("Ch 07 (Port Ops)", True),
    156.375: ("Ch 67 (UK Coastguard Safety)", True),
    156.400: ("Ch 08 (Ship-to-Ship)", True),
    156.425: ("Ch 72 (Ship-to-Ship)", True),
    156.450: ("Ch 09 (Pilot / Calling)", True),
    156.475: ("Ch 69 (Port / Intership)", True),
    156.500: ("Ch 10 (Pollution / SAR)", True),
    156.525: ("Ch 70 (DSC Distress Data)", False),
    156.550: ("Ch 11 (Port / VTS)", True),
    156.575: ("Ch 71 (Port Ops)", True),
    156.600: ("Ch 12 (Port / Milford VTS)", True),
    156.650: ("Ch 13 (Bridge-to-Bridge)", True),
    156.675: ("Ch 73 (Coastguard Working)", True),
    156.700: ("Ch 14 (Port / VTS)", True),
    156.725: ("Ch 74 (Port Ops)", True),
    156.750: ("Ch 15 (On-Board)", True),
    156.800: ("Ch 16 (DISTRESS & CALLING)", True),
    156.850: ("Ch 17 (On-Board / SAR)", True),
    156.875: ("Ch 77 (Ship-to-Ship)", True),
    161.600: ("Ch 20 (Port Duplex)", True),
    161.750: ("Ch 23 (Coastguard MSI)", True),
    161.800: ("Ch 24 (Public Corr)", True),
    161.825: ("Ch 84 (Coastguard MSI)", True),
    161.850: ("Ch 25 (Public Corr)", True),
    161.900: ("Ch 26 (Public Corr)", True),
    161.925: ("Ch 86 (Coastguard MSI)", True),
    161.950: ("Ch 27 (Public Corr)", True),
    161.975: ("AIS 1 (Ship Data)", False),
    162.025: ("AIS 2 (Ship Data)", False),
}

def publish_state(payload: dict):
    ensure_mqtt()
    if mqtt_client.is_connected():
        mqtt_client.publish(SCAN_TOPIC, json.dumps(payload), retain=True)

def run_scanner():
    ensure_mqtt()
    print(
        f"Starting Marine VHF Band Scanner (Gain: {GAIN}, Threshold: +{THRESHOLD_DB} dB, Voice only: {VOICE_ONLY})...",
        flush=True,
    )
    cmd = ["rtl_power", "-f", "156.000M:162.050M:25k", "-i", "2", "-g", GAIN, "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, bufsize=1)

    sweep_bins = {}
    last_timestamp = None

    for line in proc.stdout:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 7:
            continue
        ts = f"{parts[0]} {parts[1]}"
        if last_timestamp and ts != last_timestamp and sweep_bins:
            process_sweep(last_timestamp, sweep_bins)
            sweep_bins.clear()
        last_timestamp = ts

        hz_low = float(parts[2])
        hz_step = float(parts[4])
        db_vals = [float(x) for x in parts[6:]]

        for idx, db in enumerate(db_vals):
            freq_mhz = round((hz_low + idx * hz_step) / 1_000_000.0, 3)
            sweep_bins[freq_mhz] = db

def process_sweep(ts: str, bins: dict):
    noise_floor = statistics.median(bins.values())
    cutoff = noise_floor + THRESHOLD_DB

    active = []
    for freq_mhz, (label, is_voice) in sorted(MARINE_CHANNELS.items()):
        if VOICE_ONLY and not is_voice:
            continue
        nearest_freq = min(bins.keys(), key=lambda f: abs(f - freq_mhz))
        if abs(nearest_freq - freq_mhz) <= 0.015:
            db = bins[nearest_freq]
            snr = round(db - noise_floor, 1)
            if db >= cutoff:
                active.append({"channel": label, "freq_mhz": freq_mhz, "snr_db": snr})

    active_names = [a["channel"] for a in active]
    summary = ", ".join(active_names) if active_names else "None"

    if active_names or LOG_LEVEL == "debug":
        print(f"[{ts}] Noise: {noise_floor:.1f} dB | Active: {summary}", flush=True)

    publish_state(
        {
            "active_count": len(active_names),
            "active_channels": active_names,
            "summary": summary,
            "noise_floor_db": round(noise_floor, 1),
            "voice_only": VOICE_ONLY,
            "details": active,
        }
    )

if __name__ == "__main__":
    while True:
        try:
            run_scanner()
        except Exception as e:
            print(f"[ERROR] Scanner crashed: {e} — restarting in 3s...", flush=True)
            time.sleep(3)
