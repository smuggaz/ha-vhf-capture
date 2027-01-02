#!/usr/bin/env python3
import json
import os
import subprocess
import time
import wave
import numpy as np
from scipy.signal import decimate, firwin, lfilter

with open("/data/options.json", "r", encoding="utf-8") as f:
    OPTS = json.load(f)

RAW_FREQS = OPTS.get("capture_frequencies") or ["156.800M"]
VOICE_ONLY = bool(OPTS.get("voice_only", True))
GAIN = str(OPTS.get("gain", 35))
SQUELCH_LEVEL = float(OPTS.get("squelch", 50))
LOG_LEVEL = OPTS.get("log_level", "info")

OUT_DIR = "/share/vhf_clips"
os.makedirs(OUT_DIR, exist_ok=True)

DATA_FREQS = {156.525, 161.975, 162.025}

freqs_mhz = []
for item in RAW_FREQS:
    val = round(float(str(item).upper().replace("M", "").strip()), 4)
    if VOICE_ONLY and round(val, 3) in DATA_FREQS:
        print(f"Skipping non-audible data channel {val:.3f} MHz (voice_only=true)", flush=True)
        continue
    freqs_mhz.append(val)

if not freqs_mhz:
    freqs_mhz = [156.800]

SAMPLE_RATE = 2_400_000  # 2.4 MSPS
DECIM1 = 15              # 2.4 MHz -> 160 kHz
DECIM2 = 10              # 160 kHz -> 16 kHz audio
AUDIO_RATE = 16_000
BLOCK_SAMPLES = 240_000  # 0.1 second blocks

center_mhz = round((min(freqs_mhz) + max(freqs_mhz)) / 2.0, 4)
center_hz = int(center_mhz * 1_000_000)

lpf_taps = firwin(65, 7500.0, fs=SAMPLE_RATE // DECIM1)

# Map SQUELCH_LEVEL (0-150) to required dB above noise floor:
# 50 -> ~8 dB SNR, 70 -> ~12 dB SNR, 90 -> ~16 dB SNR
REQUIRED_SNR_DB = max(3.0, (SQUELCH_LEVEL - 10.0) * 0.2)

class ChannelState:
    def __init__(self, freq_mhz: float):
        self.freq_mhz = freq_mhz
        self.offset_hz = (freq_mhz - center_mhz) * 1_000_000.0
        self.tag = f"{freq_mhz:.3f}".replace(".", "_")
        self.phase = 0.0
        self.zi = np.zeros(len(lpf_taps) - 1, dtype=np.complex64)
        self.prev_sample = np.complex64(0)
        self.noise_floor_db = None
        self.open_blocks = 0
        self.recording = False
        self.audio_buf = []
        self.silence_blocks = 0

    def process_block(self, iq: np.ndarray, t_vec: np.ndarray):
        rot = np.exp(-1j * (2.0 * np.pi * self.offset_hz * t_vec + self.phase)).astype(np.complex64)
        self.phase = float((self.phase + 2.0 * np.pi * self.offset_hz * (len(iq) / SAMPLE_RATE)) % (2.0 * np.pi))
        shifted = iq * rot

        stage1 = decimate(shifted, DECIM1, ftype="fir", zero_phase=False)
        filtered, self.zi = lfilter(lpf_taps, 1.0, stage1, zi=self.zi)

        power = max(float(np.mean(np.abs(filtered) ** 2)), 1e-12)
        power_db = 10.0 * np.log10(power)

        if self.noise_floor_db is None:
            self.noise_floor_db = power_db

        snr_db = power_db - self.noise_floor_db

        # Slowly track noise floor only when channel is quiet
        if snr_db < REQUIRED_SNR_DB * 0.6:
            self.noise_floor_db = 0.95 * self.noise_floor_db + 0.05 * power_db

        if snr_db >= REQUIRED_SNR_DB:
            self.open_blocks += 1
            self.silence_blocks = 0
            # Require 2 consecutive 0.1s blocks above SNR to ignore brief static clicks
            if self.open_blocks >= 2:
                self.recording = True
        else:
            self.open_blocks = 0
            if self.recording:
                self.silence_blocks += 1
                if self.silence_blocks > 15:  # 1.5s silence -> finish clip
                    self.flush_clip()
                    return

        if self.recording:
            s = np.concatenate(([self.prev_sample], filtered))
            self.prev_sample = filtered[-1]
            demod = np.angle(s[1:] * np.conj(s[:-1]))

            audio = decimate(demod, DECIM2, ftype="fir", zero_phase=False)
            audio = np.clip(audio * 12000.0, -32767, 32767).astype(np.int16)
            self.audio_buf.append(audio)

            if len(self.audio_buf) >= 600:
                self.flush_clip()

    def flush_clip(self):
        # Require at least 0.8s (8 blocks) of sustained signal to filter out static bursts
        if len(self.audio_buf) >= 8:
            pcm = np.concatenate(self.audio_buf)
            ts = time.strftime("%Y%m%d_%H%M%S")
            tmp_path = os.path.join(OUT_DIR, f".tmp_vhf_{self.tag}_{ts}.wav")
            final_path = os.path.join(OUT_DIR, f"vhf_{self.tag}_{ts}.wav")
            with wave.open(tmp_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(AUDIO_RATE)
                wf.writeframes(pcm.tobytes())
            os.replace(tmp_path, final_path)
        self.audio_buf.clear()
        self.recording = False
        self.open_blocks = 0
        self.silence_blocks = 0

def run():
    channels = [ChannelState(f) for f in freqs_mhz]
    print(
        f"Starting Multi-Channel VHF Capture: center={center_mhz} MHz, channels={[c.freq_mhz for c in channels]}, gain={GAIN}, squelch={SQUELCH_LEVEL} (SNR>={REQUIRED_SNR_DB:.1f} dB)",
        flush=True,
    )
    cmd = [
        "rtl_sdr",
        "-f", str(center_hz),
        "-s", str(SAMPLE_RATE),
        "-g", GAIN,
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=BLOCK_SAMPLES * 2)
    t_vec = np.arange(BLOCK_SAMPLES, dtype=np.float64) / SAMPLE_RATE

    while True:
        raw = proc.stdout.read(BLOCK_SAMPLES * 2)
        if not raw or len(raw) < BLOCK_SAMPLES * 2:
            break
        u8 = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
        iq = ((u8[0::2] - 127.5) + 1j * (u8[1::2] - 127.5)) / 127.5
        for ch in channels:
            ch.process_block(iq, t_vec)

if __name__ == "__main__":
    while True:
        try:
            run()
        except Exception as exc:
            print(f"[ERROR] Multi-channel capture error: {exc} — restarting in 3s...", flush=True)
            time.sleep(3)
