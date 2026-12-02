# Reconnected hardware diagnostic journal

2026-12-02 (Asia/Calcutta)
- User confirmed crossed TX/RX, common GND, and reconnected controller USB.
- COM9 M115 again confirmed running build 15:08:50. USB console responds normally.
- Phone initially re-enumerated unauthorized; user approved USB debugging, restoring adb access.
- Reverse-direction text commands M118 P1 PWLINK_TX_PROBE executed with USB ok responses. No actuator commands were sent. However the phone was on Airtel at the later status check, so absence of phone UDP RX in this attempt is INCONCLUSIVE for the reverse UART path.
- A subsequent controlled test explicitly requested CUAVWLink_41224a, polled Wi-Fi association, and stopped before UART probing because the phone did not join the hotspot. Its assertion failure and native Wi-Fi status are preserved. No actuator commands sent.
- Current network obstruction: phone cannot consistently establish/stay on the bridge hotspot; this must be resolved before making a physical UART-forwarding conclusion. User was asked to power-cycle only PW-Link and confirm manual hotspot joining, leaving controller/USB powered.
- No new source edits or firmware flash in this iteration. No claim that the stock bridge is incompatible or that baud/wiring is the proven remaining cause.
