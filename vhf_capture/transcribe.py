#!/usr/bin/env python3
import asyncio
import json
import os
import re
import sys
import wave
import paho.mqtt.publish as publish
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.asr import Transcribe, Transcript
from wyoming.client import AsyncTcpClient

WAV_PATH = sys.argv[1]
with open("/data/options.json", "r", encoding="utf-8") as f:
    OPTS = json.load(f)

LOG_LEVEL = OPTS.get("log_level", "info")

def debug(msg):
    if LOG_LEVEL == "debug":
        print(f"[DEBUG] {msg}", flush=True)

async def transcribe_wav(path: str) -> str:
    whisper_host = OPTS.get("whisper_host", "core-whisper")
    whisper_port = int(OPTS.get("whisper_port", 10300))

    with wave.open(path, "rb") as wf:
        rate = wf.getframerate()
        width = wf.getsampwidth()
        channels = wf.getnchannels()
        pcm_data = wf.readframes(wf.getnframes())

    if len(pcm_data) < rate * width:
        debug(f"Skipping very short clip ({len(pcm_data)} bytes)")
        return ""

    async with AsyncTcpClient(whisper_host, whisper_port) as client:
        await client.write_event(Transcribe(language="en").event())
        await client.write_event(AudioStart(rate=rate, width=width, channels=channels).event())

        chunk_size = rate * width
        for i in range(0, len(pcm_data), chunk_size):
            chunk = pcm_data[i : i + chunk_size]
            await client.write_event(
                AudioChunk(audio=chunk, rate=rate, width=width, channels=channels).event()
            )

        await client.write_event(AudioStop().event())

        while True:
            event = await client.read_event()
            if event is None:
                break
            if Transcript.is_type(event.type):
                return Transcript.from_event(event).text.strip()
    return ""

def publish_mqtt(text: str, wav_path: str):
    host = OPTS.get("mqtt_host", "core-mosquitto")
    port = int(OPTS.get("mqtt_port", 1883))
    user = OPTS.get("mqtt_user") or None
    password = OPTS.get("mqtt_password") or None
    prefix = OPTS.get("mqtt_topic_prefix", "sdr/vhf").rstrip("/")

    match = re.search(r"vhf_(\d+_\d+)", os.path.basename(wav_path))
    channel_tag = match.group(1) if match else "ch16"
    topic = f"{prefix}/{channel_tag}/transcript"

    auth = {"username": user, "password": password} if user else None
    publish.single(topic, payload=text, hostname=host, port=port, auth=auth, retain=True)
    print(f"[MQTT] Published to {topic}: {text}", flush=True)

async def main():
    text = await transcribe_wav(WAV_PATH)
    if text:
        publish_mqtt(text, WAV_PATH)
    else:
        debug("Whisper returned empty transcript.")

if __name__ == "__main__":
    asyncio.run(main())
