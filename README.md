# VHF Marine Capture & Band Scanner for Home Assistant

Home Assistant OS add-on for monitoring Marine VHF (`156.0`–`162.05 MHz`) with an RTL-SDR USB dongle, **Wyoming Whisper**, and **MQTT**.

## Modes
- **`scan` (Band Scanner):** Sweeps `156.000`–`162.050 MHz` every 2 seconds via `rtl_power` and publishes active Marine VHF channels and SNR levels to `sdr/vhf_marine/activity`.
- **`capture` (Audio + Whisper Transcription):** Records squelch-gated `.wav` clips to `/share/vhf_clips`, trims old files past `max_clips`, transcribes speech via Home Assistant's **Whisper** add-on, and publishes text to `sdr/vhf_ch16/transcript`.

## Setup
1. Add `https://github.com` under **Settings > Apps (Add-ons) > Install > three dots > Repositories**.
2. Install **VHF Marine Capture** (plus **Mosquitto broker**, and **Whisper** if using `capture` mode).
3. Enter your `mqtt_user` and `mqtt_password` in the add-on's **Configuration** tab and click **Start**.

## Home Assistant Sensors (`configuration.yaml`)
```yaml
mqtt:
  sensor:
    - name: "Marine VHF Active Channels"
      state_topic: "sdr/vhf_marine/activity"
      value_template: "{{ value_json.summary }}"
      json_attributes_topic: "sdr/vhf_marine/activity"
      icon: "mdi:radar"

    - name: "VHF Ch 16 Last Transcript"
      state_topic: "sdr/vhf_ch16/transcript"
      icon: "mdi:radio-handheld"
```
