# Build Manual

Use the CLI scripts in android-app/scripts from the repository root. Android SDK/JDK/Gradle versions, commands and output paths will be recorded after the first verified build.

The APK is a locally signed debug build for installation/testing, not a Play Store release. Firmware and bridge hardware checks are separate from Android build checks.

Verified tools: Gradle 8.7, Android Gradle Plugin 8.6.1, Android API/build tools 35, full Temurin JDK 21. Run python android-app/scripts/bootstrap_tools.py, install SDK platforms;android-35 and build-tools;35.0.0, then run ./android-app/scripts/build.ps1. APK output: android-app/app/build/outputs/apk/debug/app-debug.apk. Downloads and hashes are recorded in records/pwlink-android/2026-12-02-01/tool-downloads.json.

Build/test/lint passed on attempt 06: 8 unit tests, zero failures. Durable APK: records/pwlink-android/2026-12-02-02/artifacts/PWLink-Solenoids-debug.apk. Debug signing key remains local under android-app/.signing; preserve it to allow APK updates without uninstalling.
