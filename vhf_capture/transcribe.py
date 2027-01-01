#!/usr/bin/env python3
import asyncio
import sys
import wave
from wyoming.asr import Transcribe, Transcript
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.client import AsyncTcpClient

async def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(1)

    wav_path = sys.argv[1]
    host = sys.argv[2]
    port = int(sys.argv[3])

    with wave.open(wav_path, "rb") as wf:
        rate = wf.getframerate()
        width = wf.getsampwidth()
        channels = wf.getnchannels()
        audio_bytes = wf.readframes(wf.getnframes())

    async with AsyncTcpClient(host, port) as client:
        await client.write_event(Transcribe(language="en").event())
        await client.write_event(AudioStart(rate=rate, width=width, channels=channels).event())

        chunk_size = rate * width * channels  # 1 second chunks
        for i in range(0, len(audio_bytes), chunk_size):
            chunk = audio_bytes[i : i + chunk_size]
            await client.write_event(
                AudioChunk(audio=chunk, rate=rate, width=width, channels=channels).event()
            )

        await client.write_event(AudioStop().event())

        while True:
            event = await client.read_event()
            if event is None:
                break
            if Transcript.is_type(event.type):
                transcript = Transcript.from_event(event)
                print(transcript.text.strip())
                break

if __name__ == "__main__":
    asyncio.run(main())
