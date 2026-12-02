# Android app iteration journal

2026-12-02 (Asia/Calcutta)
- User confirmed X/Y/Z sequence and requested defaults of 2 seconds for all three variables.
- Native Android UI implemented with linked sliders/text, 0-10 second bounds, 2.00-second first-install defaults, Wi-Fi network request and controller readiness check.
- Pure-Java UDP client sends a complete native Marlin macro once, waits for a unique completion marker, rejects duplicate triggers and marks missing completion as uncertain.
- Test simulation uses loopback UDP only; no physical output commands sent.
- Build/test attempt 01 starting. Physical Android/PW-Link validation remains separate.
- Attempt 01 stopped because PowerShell ErrorActionPreference=Stop treated keytool successful stderr status as a terminating error. Build script now relies on native exit codes for keytool/Gradle. Signing key is local and excluded from Git.
- Build attempt 02 reached Android compilation but failed because the bundled IDE Java runtime had javac but no jlink. Preparing a full verified Temurin JDK 21. User connected Samsung SM-S921E (Android 16/API36) in USB debug mode and explicitly authorized app installation/testing.
- APK compiled and installed on the user-authorized Samsung phone. Core JVM macro/loopback UDP tests passed. Initial UI capture showed secure lock screen; requested user unlock. Lint attempts 03/04 failed on resource IDs and Android <=32 location declarations; both source issues fixed for attempt 05. No physical actuator sequence sent.
- Attempt 06 PASS: unit tests, APK and lint completed. Installed initial APK and verified phone joined CUAVWLink_41224a without changing computer Wi-Fi. All visible timing fields were 2.00 seconds. Controller handshake did not reply; user confirmed the 57600-baud firmware is NOT flashed yet, so physical integration remains pending. Subsequent UI edit probe found no EditText in the current phone screen; no change was made by that failed probe. Updating phone to final lint-clean build.
