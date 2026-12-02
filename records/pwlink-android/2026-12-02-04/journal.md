# PW-Link two-end diagnostic journal

2026-12-02 (Asia/Calcutta)
- USB M115 confirmed new expected build 15:08:50 is executing; previous firmware mismatch is resolved.
- Added read-only M118 P0 PWLINK_RX_PROBE before M115 probes, plus UDP TX/RX diagnostic logging. Updated mock handshake test; build/tests/lint PASS.
- Samsung temporary network-request flow failed with a system Could not connect dialog on one attempt. Added fallback to bind an already-joined on-link Wi-Fi network. Build/tests/lint PASS; updated APK installed.
- Joined phone to CUAVWLink_41224a through standard Android Wi-Fi command. Phone 192.168.4.3; gateway ping via wlan0 passed 2/2. Computer network was not changed.
- Confirmed Android UDP sends to 192.168.4.1 ports 14550 and 14555. No UDP RX packets logged. Simultaneous USB capture received no PWLINK_RX_PROBE marker, so no end-to-end G-code forwarding demonstrated.
- A reverse-direction UART test (M118 P1 text only) could not run because COM9 disappeared before port open; re-enumeration confirmed controller USB absent. No reverse-direction commands were sent by that failed attempt. Requested USB reconnection and confirmation of crossed TX/RX/shared GND.
- No solenoid, motion or heating commands sent. No additional firmware flash performed.
- Current uncertainty: serial wiring, actual bridge baud/autodetection, module UDP input behavior or stock-firmware raw G-code forwarding. No single cause claimed proven.
