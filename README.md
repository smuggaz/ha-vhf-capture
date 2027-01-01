# VHF Marine Capture & Transcription for Home Assistant

Squelch-gated Marine VHF audio recorder and speech-to-text pipeline for Home Assistant OS using an RTL-SDR USB dongle (`rtl_fm` + `sox`), **Wyoming Whisper**, and **MQTT**.

## Features
- **Squelch-gated recording:** Listens continuously on Marine VHF (default `156.800M` / Channel 16) and records only when a transmission breaks squelch.
- **Automatic SD card protection:** Trims the oldest `.wav` recordings in `/share/vhf_clips` once `max_clips` is reached.
- **Real-time logging:** Logs every captured transmission and file size in the add-on's **Log** tab.
- **Speech-to-text via Whisper + MQTT (Optional):** Transcribes captured audio clips using Home Assistant's **Whisper** add-on over the Wyoming protocol and publishes the text to an MQTT sensor.

---

## 1. Installation

1. In Home Assistant, go to **Settings > Apps (Add-ons) > Install**.
2. Click the **three-dots menu (top right) > Repositories**.
3. Paste `https://github.com` and click **Add**.
4. Click **three-dots menu > Check for updates** (or refresh the browser), open **VHF Marine Capture**, and click **Install**.
5. Plug your RTL-SDR dongle into a **USB 2.0 port** on your Raspberry Pi (ideally via a short USB extension cable to reduce RF interference) and click **Start**.

---

## 2. Configuration Options

Configure these fields in the add-on's **Configuration** tab:

| Option | Default | Description |
| :--- | :--- | :--- |
| `frequency` | `"156.800M"` | Target VHF frequency (e.g., `156.800M` for Marine Channel 16). |
| `gain` | `35` | RTL-SDR tuner gain in dB (`0`–`49`). Increase if weak stations don't break squelch; decrease if local noise floods the receiver. |
| `squelch` | `50` | Squelch threshold (`0`–`150`). Raise if static triggers empty recordings; lower if valid transmissions are missed. |
| `max_clips` | `50` | Maximum number of `.wav` files kept in `/share/vhf_clips` before oldest files are deleted. |
| `whisper_host` | `"core-whisper"` | Hostname of your Home Assistant Whisper add-on (`core-whisper` when using the official add-on). |
| `whisper_port` | `10300` | Wyoming protocol TCP port exposed by the Whisper add-on. |
| `mqtt_topic` | `"sdr/vhf_ch16/transcript"` | MQTT topic where transcribed text is published. |

---

## 3. Setting Up Whisper Transcription & MQTT

### Step A: Install Prerequisites in Home Assistant
1. Install and start the official **Whisper** add-on (`faster-whisper`). On a Raspberry Pi 4, leave the model on `auto` (`tiny-int8`) or `base-int8` to keep RAM usage low.
2. Install and start the **Mosquitto broker** add-on (or ensure an MQTT broker is configured under **Settings > Devices & services**).

### Step B: Create the Transcript Sensor in Home Assistant
Add the following to your `configuration.yaml` (and restart Home Assistant or reload **Manually configured MQTT entities**):

```yaml
mqtt:
  sensor:
    - name: "VHF Ch 16 Last Transcript"
      state_topic: "sdr/vhf_ch16/transcript"
      icon: "mdi:radio-handheld"
```

---

## 4. Legal & Privacy Notice (UK)
Under the UK **Wireless Telegraphy Act 2006**, intercepting or recording non-public radio transmissions without authorisation is restricted. Keep captured audio clips and transcripts strictly private on your local network.
