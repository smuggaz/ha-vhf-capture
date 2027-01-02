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
## Reference 

• Distress, Safety & Calling
	• Ch 16 (156.800 MHz): International distress, urgency, safety, and initial calling.
	• Ch 67 (156.375 MHz): UK small craft safety and HM Coastguard working channel.
	• Ch 13 (156.650 MHz): Bridge-to-bridge navigation safety.
	• Ch 00 (156.000 MHz): HM Coastguard and RNLI search-and-rescue coordination.
• Port & Harbour Operations
	• Ch 11 (156.550 MHz), Ch 12 (156.600 MHz), Ch 14 (156.700 MHz): Harbour masters, VTS, and port traffic control.
	• Ch 68 (156.425 MHz), Ch 69 (156.475 MHz), Ch 71 (156.575 MHz), Ch 74 (156.725 MHz): Secondary port and commercial operations.
• Ship-to-Ship (Intership)
	• Ch 06 (156.300 MHz), Ch 08 (156.400 MHz), Ch 72 (156.625 MHz), Ch 77 (156.875 MHz): Primary leisure and commercial vessel-to-vessel traffic.
	• Ch 10 (156.500 MHz) & Ch 73 (156.675 MHz): Pollution control and secondary Coastguard safety broadcasts.
• Marinas, Clubs & Coastguard Broadcasts
	• Ch 80 (157.025 / 161.625 MHz): UK marinas and harbour berthing.
	• Ch M / 37A (157.850 MHz) & Ch M2 (161.425 MHz): UK yacht clubs, race committees, and private marinas.
	• Ch 62 (160.725 MHz), Ch 63 (160.775 MHz), Ch 64 (160.825 MHz): HM Coastguard Maritime Safety Information (MSI) and weather forecasts (shore Tx).
	• Ch 65 (156.275 / 160.875 MHz): National Coastwatch Institution (NCI) routine radio checks.
• Digital / Data Only (Skipped when voice_only: true)
	• Ch 70 (156.525 MHz): Digital Selective Calling (DSC) alerts only.
	• AIS 1 (161.975 MHz) & AIS 2 (162.025 MHz): Automatic Identification System vessel transponder data.
