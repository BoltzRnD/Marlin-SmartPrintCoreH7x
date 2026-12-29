# Project Tasklist

Initial scope (M1-M2): inspect existing heater output control and build SmartPrintCoreH7x. Follow-up scope (M3-M4): repurpose PA10, PE1 and PB11 as manual digital solenoids and document G-codes.

## M1 - Heater control inspection
- [x] T1.1 Trace active settings, board pins and output implementation.
- [x] T1.2 Record the findings and limitations.

## M2 - Board firmware build
- [x] T2.1 Build the existing configuration using STM32H743Vx_spc.
- [x] T2.2 Archive inputs, build log, available binaries, checksums and results.
- [x] T2.3 Update manuals and commit this task's records.

## M3 - Digital solenoid outputs (user requested)
- [x] T3.1 Map PA10, PE1 and PB11 to independent manual solenoids; remove heater/fan ownership and initialize off.
- [x] T3.2 Verify source control path and document on/off G-codes.

## M4 - Solenoid firmware build
- [x] T4.1 Compile SmartPrintCoreH7x with the solenoid configuration.
- [x] T4.2 Archive inputs, validation, logs, artifacts and checksums; update manuals and commit.

## M5 - USB COM9 communication (user requested)
- [x] T5.1 Identify COM9 and test read-only G-code communication; inspect serial routing.
- [x] T5.2 Correct USB serial routing if required and build the firmware.
- [x] T5.3 Archive diagnostics/build results, update manuals and commit; report any hardware verification still required.
- [x] T5.4 Install the USB-enabled build and verify M115/M105 replies on the physical board (user confirmed flashing; live replies verified).
- [x] T5.5 Investigate persistent silence after user-confirmed flashing: capture startup and trace USB/runtime pin ownership.

## M6 - PW-Link firmware and wiring MVP
- [x] T6.1 Confirm documented bridge transport, baud rate and UART wiring; record architecture and implementation plan.
- [x] T6.2 Configure compatible UART2 baud while retaining USB and digital solenoids; build and archive firmware.

## M7 - Android sequence-control MVP
- [x] T7.1 Build a simple Android screen with Wi-Fi connection, three linked slider/text controls (0-10 seconds) and Trigger.
- [x] T7.2 Implement UDP handshake, complete onboard-timed S0/X/OFF/Y/S1/Z/OFF macro and completion reporting; prevent duplicate triggers.

## M8 - Build, validation and delivery
- [x] T8.1 Test sequence boundaries/order and UDP communication using a simulated bridge; compile an installable APK and inspect the UI where tooling permits.
- [ ] T8.2 Archive all attempts/results, update user/build/developer/run manuals, commit feature groups and report physical hardware checks separately.

T8.2 physical status (2026-12-02): stock CUAV query identified from official HFlight; two Wi-Fi-bound query attempts received no reply. Android/PC module-only loopback also received no data. Archived iterations06/07; physical controller Wi-Fi handshake and actuator sequence remain unverified.


## M9 - ArduPilot PWM input feasibility (user requested)
- [x] T9.1 Check endstop pin capabilities and existing firmware ownership; archive findings and identify electrical/behavior decisions before implementation.
- [x] T9.2 Implement PC0 PWM capture and one-shot 2s/2s/2s sequence; release X endstop and reject homing while this mode is enabled.
- [x] T9.3 Verify timing, rearming, invalid/lost signal handling and compile SmartPrintCoreH7x.
- [x] T9.4 Archive build/source/results, update manuals and commit; physical input/actuator test remains separate.
- [x] T9.5 Verify PC0 5V tolerance and firmware pull configuration; correct, rebuild and archive findings.

## M10 - PX4-compatible USB bootloader (user requested)
- [x] T10.1 Check upstream STM32H723 support, board USB/clock/pins and flash layout; record the bootloader architecture extension.
- [x] T10.2 Build a board-specific ArduPilot bootloader that holds all three solenoids OFF; package offset Marlin firmware for uploader.py.
- [x] T10.3 Validate flash layout, package metadata and upload tooling; archive source/build artifacts and update manuals.
- [x] T10.4 Commit and deliver the installation/update procedure; distinguish build checks from physical installation and USB upload testing.

M10 delivery: software and documentation complete; physical installation/USB transfer remain untested and require the initial SWD/ROM-DFU connection. No hardware write has been performed.

- [x] T10.5 Investigate user-reported bootloader exit/Marlin USB failure; add board-specific vector checks and reset-like handoff, rebuild and archive. Physical retest pending.

- [x] T10.6 Add CRC-checked MAVLink reboot-to-bootloader support, verify uploader compatibility, and publish builds through one fixed folder.

- [x] T9.6 Set PWM-triggered S0 and S1 activation to10seconds each, preserve2second OFF wait, verify and rebuild fixed builds/ outputs.

- [x] T9.7 Configure X A4988, single Z, Cartesian motion, active-low endstops and movement without homing; verify/build fixed outputs.

- [x] T9.8 Reassign former X-max PC0 to X-min, disable PWM input and physical max endstops, restore min-direction homing, build fixed outputs and document Z probe behavior.

- [x] T9.9 Compare stepper configurations against the user-identified working copy; report driver-selection differences without overriding previously requested driver choices.

- [x] T9.10 Set X to user-confirmed DRV8825, preserve Y/Z selections and rebuild fixed outputs.

- [x] T9.11 Use user-confirmed PC2 Z-min for homing instead of the forced PA4 probe; verify homing settings and rebuild fixed outputs with DRV8825 X.
