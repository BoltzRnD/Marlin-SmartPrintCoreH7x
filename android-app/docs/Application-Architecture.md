# Android Application Architecture

Baseline: 2026-12-02. Fixed unless the user approves a change. User requested this new app and PW-Link integration.

## What talks to what

Android screen -> Wi-Fi network selected by Android -> UDP PW-Link bridge -> UART2 -> Marlin solenoid outputs.

## Small components

- MainActivity: one screen, Wi-Fi connection, X/Y/Z sliders with editable seconds, Trigger and status.
- BridgeClient: bind UDP to the chosen Wi-Fi network, query M115, send one complete sequence, recognize its completion marker. No automatic macro retransmission.
- SequenceMacro: validate 0-10 seconds and generate the ordered native Marlin commands. Marlin G4 executes delays on the controller, not the phone.
- Existing firmware: manual SOL0=PA10, SOL1=PE1, SOL2=PB11; UART2 PA2 TX / PA3 RX plus native USB. PW-Link uses the existing UART G-code interface.

The app does not flash either device. Wi-Fi joining requires Android's normal user consent. A connected Wi-Fi radio is not treated as proof of a working controller: M115 must reply before Trigger is enabled.

One trigger sends S0 ON for X seconds, S0 OFF for Y seconds, S1 ON for Z seconds, then S1 OFF. The three timing values are seconds from 0 through 10. S2 is not part of this requested sequence.

## Folders

- android-app/app: Android Java source and resources.
- android-app/docs: user, build, developer and run manuals.
- android-app/scripts: build/test CLI entry points.
- records/pwlink-android: durable study/build/test iterations, including failed attempts and checksum manifests.
- tools/android: local downloaded build tools, ignored in Git; exact versions/download hashes recorded with builds.

Native Android Java and standard framework widgets keep dependencies small. Gradle provides a CLI build. Transport and macro code can also be tested on the JVM using loopback UDP.
