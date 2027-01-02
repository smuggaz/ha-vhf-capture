# VHF Marine Capture & Multi-Channel Scanner for Home Assistant

Home Assistant OS add-on for monitoring Marine VHF (`156.0`–`162.05 MHz`) with an RTL-SDR dongle, **RTLSDR-Airband**, **Wyoming Whisper**, and **MQTT**.

## Features
- **Multi-Channel Capture (`mode: capture`):** Simultaneously records and transcribes multiple VHF channels inside a 2.4 MHz SDR bandwidth window (e.g., `156.800M` Ch 16, `156.375M` Ch 67, `156.600M` Ch 12) and publishes each channel's transcript to `sdr/vhf/<freq>/transcript`.
- **Whole-Band Activity Scanner (`mode: scan`):** Sweeps `156.000`–`162.050 MHz` every 2 seconds and reports active Marine VHF channels and SNR levels to `sdr/vhf_marine/activity`.
- **Voice-Only Filter (`voice_only: true`):** Automatically excludes non-audible digital/data channels (`Ch 70 DSC`, `AIS 1`, `AIS 2`) from both scanner alerts and multi-channel recording.

## Installation
1. In Home Assistant, go to **Settings > Apps (Add-ons) > Install > three dots > Repositories**.
2. Add `https://github.com/smuggaz/ha-vhf-capture` and install **VHF Marine Capture**.
3. Ensure **Mosquitto broker** (and **Whisper** for transcription) are running, enter `mqtt_user` and `mqtt_password` in **Configuration**, and click **Start**.

## Home Assistant Sensors (`configuration.yaml`)
```yaml
mqtt:
  sensor:
    - name: "Marine VHF Active Channels"
      state_topic: "sdr/vhf_marine/activity"
      value_template: "{{ value_json.summary }}"
      json_attributes_topic: "sdr/vhf_marine/activity"
      icon: "mdi:radar"

    - name: "VHF Ch 16 Transcript"
      state_topic: "sdr/vhf/156_800/transcript"
      icon: "mdi:radio-handheld"

    - name: "VHF Ch 67 Transcript"
      state_topic: "sdr/vhf/156_375/transcript"
      icon: "mdi:radio-handheld"
```
