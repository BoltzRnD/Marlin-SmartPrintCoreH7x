# Run Manual

## Current driver and Z-homing correction - 2026-12-30

X is DRV8825, confirmed by the user. Y/Z remain TMC2209 pending any separate hardware correction. Minimum homing inputs are X PC0, Y PC1, Z PC2; all are active-low and all home directions are-1. Max endstop pins remain disabled. PWM input remains disabled. USE_PROBE_FOR_Z_HOMING is now disabled: Z homes against PC2, not PA4. The PA4 fixed probe configuration remains for existing bed-leveling features, and Z_SAFE_HOMING/safe XY140,140 is retained as in the working copy. For Z-only homing, XY must satisfy the existing safe-homing requirements.

Verify M119: x_min/y_min/z_min should be open when released and TRIGGERED when the corresponding switch is pressed. G28 X/Y/Z are the homing commands. No physical switch, direction or motion test was performed by this software build. Latest firmware overwrites the same files in builds/.

## Current homing configuration - 2026-12-30

The former X-max connector (PC0) is now X-min. PWM_SOLENOID_TRIGGER is disabled so PC0 has one owner and G28 is enabled. Y-min is PC1; Z-min is PC2; all physical max endstop pins are disabled (-1). X/Y/Z home direction is -1. Endstop hit polarity stays LOW. Existing Z probe on PA4, USE_PROBE_FOR_Z_HOMING and Z_SAFE_HOMING remain: G28 Z/all still require the working probe and safe XY positioning. Use G28 X for X-only homing. M119 should report x_min rather than x_max; verify the switch reports open when released and TRIGGERED when pressed before homing.

PC0 no longer accepts ArduPilot PWM triggers and no longer starts the solenoid timed sequence. Manual solenoid G-codes remain available. The PWM signal-loss watchdog is inactive with that feature disabled. Movement without homing remains allowed; existing software travel limits remain enabled (they are distinct from physical max endstop inputs). X remains A4988, motion Cartesian, and only the primary Z motor is configured. Firmware outputs are overwritten in builds/. No physical homing/endstop test has been run by this build process.

Build and upload are separate operations. This task builds firmware; it does not upload it.

The existing environment STM32H743Vx_spc actually selects STM32H723ZET6, ST-Link, flash offset 0 and flash address 0x08000000. Check the actual board MCU and use the established upload procedure.

After installing this firmware, send each solenoid command from the serial G-code console or a G-code file. See User-Manual.md for the full command table. No new UI is needed; the existing G-code interface is the control interface.

Startup: firmware BOARD_PREINIT drives PA10, PE1 and PB11 LOW. Normal operation uses M380 S0/1/2 for ON and M381 S0/1/2 for OFF. Each output is independent. There is no automatic pulse timer. To shut down normally, send all three OFF commands before disconnecting.

The native manual-solenoid feature does not participate in the existing M112 heater shutdown. Emergency de-energization requires cutting actuator power. This build has not been flashed or physically tested.

## USB G-code connection (2026-12-02)

The corrected USB build enables SERIAL_PORT_2=-1 for native USB CDC while retaining SERIAL_PORT=2 for the existing UART2 connection. Earlier archived builds did not route G-code through native USB, even though Windows could enumerate COM9.

After flashing the corrected iteration 2026-12-02-03 firmware, reconnect the USB cable and select the board's STMicroelectronics Virtual COM Port (COM9 during diagnosis). Use 250000 baud, 8 data bits, no parity, 1 stop bit, no flow control and newline (LF or CRLF) command termination. Enable the terminal connection/DTR if available. Windows can assign a different COM number after reconnecting.

Send M115 and expect FIRMWARE_NAME and an ok response. Send M105 to query configured temperatures. These commands do not actuate the solenoids. Close any other application holding the COM port before connecting.

The pre-flash probes opened COM9 successfully with both DTR low and high but received no bytes. The diagnostic port was closed afterward. USB communication is not considered restored until the corrected image is installed and a response is received on the actual board.

Verified 2026-12-02: after the user flashed iteration 03, live COM9 communication passed with 12 M115 replies and 6 M105 replies, at 250000 baud, 8N1, no flow control, DTR on, RTS off. LF and CRLF both worked. The diagnostic closed COM9 afterward. See iteration 06 for the full raw/decoded capture.

## PW-Link UART connection

For the PW-Link-compatible firmware, UART2/SBC_USART is 57600 baud, 8N1, with no hardware flow control. Connect PA2 TX to bridge RX, PA3 RX to bridge TX, GND together and the bridge's rated 5 V supply. Native USB remains available at the tested 250000 terminal setting. See records/pwlink-android/2026-12-02-01/integration-findings.md for wiring, sources and unverified hardware checks.

## PC0 PWM input check

First verify the connector signal circuit/voltage and disconnect solenoid loads. Flash the PWM build from records/pwm-input/2026-12-02-03/artifacts/firmware.bin. Keep USB at 250000, no flow control, DTR on. Send M115 to identify the running image and M119 for PWM width_us, period_us, age_us, armed and stage. Configure the chosen ArduPilot output for normal servo PWM at 50 Hz. Begin at 1000 us (armed=1 after three valid pulses). Verify the signal with M119 before any live actuator test. A subsequent 2000 us command starts the complete fixed 10/2/10-second sequence. Keep PWM running. Return to 1000 us after completion before retriggering. Disconnecting PWM during a run aborts S0/S1 after the 250 ms valid-signal timeout, subject to idle servicing latency. A static HIGH is not a valid trigger. Do not use G28 in this build.

This procedure is documented, not a claim that physical testing has passed. No autopilot output pin or voltage has yet been identified/verified. Do not connect the servo power rail to the endstop signal.

PC0 voltage check: ST DS13313 Rev5 lists PC0 as FT_ha, a 5V-tolerant digital I/O. Latest iteration03 disables both internal pulls, as required for an above-supply signal. Earlier iteration02 enabled an internal pulldown and is superseded for 5V use. Keep the controller powered while applying 5V; observe supply-dependent limits. Connector conditioning remains unverified. If no suitable board bias exists, use an external weak pulldown (e.g.47k to GND) after checking the circuit. This is a datasheet/source check, not a physical 5V test.

## PX4-compatible USB bootloader

See [bootloader build, installation and update instructions](../../bootloader/README.md). Use STM32H743Vx_spc_px4 for the application at0x08020000; the existing standalone target remains at0x08000000. Initial-install.bin contains both bootloader and application and is installed at0x08000000 through SWD/confirmed ROM DFU. Later USB updates use firmware.apj and bootloader/scripts/uploader.py, with matching private board ID60000. Builds/package checks passed; physical boot and USB update have not been tested. Do not confuse the two image types.

Current USB build files are in builds/ and overwritten in place. The bootloader-aware application accepts CRC-checked MAVLink1/2 COMMAND_LONG command246, param1=3, target system0/1, component0/1 to reboot and hold in the ArduPilot bootloader. See bootloader/README.md for limitations, commands and installation. Physical reboot/upload testing remains pending.

For different Windows COM assignments, use python builds/uploader.py --port COM9,COM10 builds/firmware.apj, replacing COM9/COM10 with the actual firmware/bootloader ports. Both must be supplied; Windows wildcard expansion is not supported by this uploader version.

Timing update2026-12-10: the PWM-triggered sequence is S0 ON10seconds, both OFF2seconds, S1 ON10seconds, both OFF. This changes the two activation durations only. Loss-of-signal handling and low-before-trigger behavior remain. Current images are overwritten in builds/.

## Motion configuration update - 2026-12-30

X driver is A4988. Z2/Z3/Z4 driver definitions and automatic multi-Z alignment are disabled; only the primary Z motor remains configured. COREXY is disabled, selecting ordinary Cartesian motion. Endstop/probe HIT_STATE settings are LOW (active-low). NO_MOTION_BEFORE_HOMING and HOME_AFTER_DEACTIVATE are disabled, permitting G0/G1 before homing. PC0/X-endstop remains the PWM sequence input; G28 remains blocked by that feature. No physical motor/endstop test has been performed.

Existing steps-per-unit are retained; an A4988's physical microstep selection must match them. X current is set on the A4988 hardware, not by TMC UART commands. Existing software travel limits remain enabled. For a deliberate bench jog without homing, M211 S0 temporarily disables those limits; G91 selects relative moves, G1 X5 F300 moves X5mm, and G1 X-5 F300 returns. Restore G90 and M211 S1 afterward. These are instructions only, not commands executed on hardware. M119 reports the configured endstop states and PWM input.

Latest firmware is overwritten in builds/firmware.apj and builds/initial-install.bin. The APJ is for an already-installed matching bootloader; initial-install.bin is installed at0x08000000 through SWD/confirmed ROM DFU.
