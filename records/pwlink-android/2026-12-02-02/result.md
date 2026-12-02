# Android build and phone test result

2026-12-02 (Asia/Calcutta)

- Final build attempt 06: PASS, assembleDebug + testDebugUnitTest + lintDebug.
- Tests: 5 macro tests + 3 real loopback-UDP tests, zero failures/errors. Covers bounds/decimals/injection, ordering, 0/10 limits, handshake, single-send completion, duplicate trigger rejection, missing completion and unreachable bridge.
- APK installed successfully on user-authorized Samsung SM-S921E, Android 16/API36, device RZCYA02JX5M. Latest build update also installed successfully.
- Phone UI screenshot inspected: default fields 2.00 seconds; slider controls and status rendered. Screen scrolls to reach lower controls. Initial app joined CUAVWLink_41224a via Android network request; PC internet unchanged.
- Physical controller handshake: NOT VERIFIED. User says new 57600-baud firmware is not flashed yet. No physical actuator sequence triggered.
- Full phone interaction checks remain incomplete: phone relocked before slider/text edit probe; that probe made no edit. Latest installed build launch was behind lock screen.
- Durable APK: artifacts/PWLink-Solenoids-debug.apk. Unit XML and lint report preserved under test-results/. Failed attempts retained in logs.
- Firmware to flash: records/pwlink-android/2026-12-02-01/artifacts/firmware.bin.

Known transport limitation: manufacturer says transparent UDP, but raw G-code forwarding through this exact stock PW-Link still needs M115 verification after the baud-matched firmware is flashed. Trigger is locked until the app receives a valid Marlin handshake. Macros are never automatically resent; missing completion means uncertain outcome.
