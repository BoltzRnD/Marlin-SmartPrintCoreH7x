# PW-Link / Android integration journal

2026-12-02 (Asia/Calcutta)
- User requested PW-Link UART/Wi-Fi integration and an Android app in a separate folder, with three 0-10 second timing controls and a sequence trigger.
- Scope: S0 on X, S0 off/wait Y, S1 on Z, S1 off. Requested confirmation; independent research proceeds while awaiting hardware wiring/firmware information.
- Manufacturer sources describe transparent serial UDP on port 14550 and 57600/115200 baud. Existing UART2 is PA2 TX / PA3 RX at 250000; native USB is already enabled.
- App architecture created separately in android-app/docs. Existing firmware architecture document remains fixed.
- No Android device listed by adb. Existing JDK found in PyCharm's bundled jbr; Android SDK/Gradle not found in standard locations yet.
- No firmware flashed, network changed or actuator commands sent.
- User confirmed original CUAV firmware, already wired to SBC_USART PA2/PA3, and confirmed the X/Y/Z sequence. Elevated read-only Wi-Fi scan showed only the existing internet SSID; PW-Link hotspot not visible at this time. No network changed.
- M6 build passed: 338.96 s, flash 241300 bytes, RAM 34752 bytes. BIN/ELF archived. UART2 changed to 57600; native USB kept at its terminal setting; PA10 removed from USB-ID map. No flashing.
- User powered PW-Link on and cautioned that joining its hotspot could disconnect internet. Keeping PC on current network during downloads/builds; no network switch without checking first.
- Tool bootstrap attempt 03 failed with HTTP 403 on the Adoptium API from Python. Official API was inspected through web tools; attempt 04 uses the verified, pinned official release URL/hash directly. Computer internet remains connected.
