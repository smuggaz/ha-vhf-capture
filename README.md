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

    - name: "VHF Ch 00 Transcript"
      state_topic: "sdr/vhf/156_000/transcript"
      icon: "mdi:radio-handheld"

    - name: "VHF Ch 12 Transcript"
      state_topic: "sdr/vhf/156_600/transcript"
      icon: "mdi:radio-handheld"

    - name: "VHF Ch 14 Transcript"
      state_topic: "sdr/vhf/156_700/transcript"
      icon: "mdi:radio-handheld"

    - name: "VHF Ch 69 Transcript"
      state_topic: "sdr/vhf/156_475/transcript"
      icon: "mdi:radio-handheld"
```
## Marine VHF Channel Reference (UK & International)

| Channel | Frequency (MHz) | Primary Use |
| :--- | :--- | :--- |
| **Ch 16** | `156.800` | International distress, urgency, safety & initial calling |
| **Ch 67** | `156.375` | UK small craft safety & HM Coastguard working channel |
| **Ch 13** | `156.650` | Bridge-to-bridge navigation safety |
| **Ch 00** | `156.000` | HM Coastguard & RNLI search-and-rescue coordination |
| **Ch 12** | `156.600` | Port operations & Vessel Traffic Services (Milford Haven VTS primary) |
| **Ch 14** | `156.700` | Secondary port operations & harbour control (Milford VTS / Fishguard Harbour) |
| **Ch 69** | `156.475` | Commercial port & ferry terminal operations (Fishguard / Stena Line) |
| **Ch 06** | `156.300` | Primary ship-to-ship & SAR aircraft coordination |
| **Ch 08** | `156.400` | Commercial ship-to-ship |
| **Ch 72** | `156.625` | Leisure ship-to-ship |
| **Ch 77** | `156.875` | Leisure ship-to-ship |
| **Ch 80** | `157.025 / 161.625` | UK marinas & harbour berthing |
| **Ch M (37A)** | `157.850` | UK yacht clubs & race committees |
| **Ch M2** | `161.425` | UK yacht clubs & private marinas |
| **Ch 62 / 63 / 64** | `160.725 – 160.825` | HM Coastguard Maritime Safety Information (MSI) & weather |
| **Ch 65** | `156.275 / 160.875` | National Coastwatch Institution (NCI) radio checks |
| **Ch 70** *(data)* | `156.525` | Digital Selective Calling (DSC) — skipped when `voice_only: true` |
| **AIS 1 & 2** *(data)* | `161.975 / 162.025` | Vessel AIS transponder data — skipped when `voice_only: true` |

