# SmartPrintCoreH7x USB updates

## Current driver and Z-homing correction - 2026-12-30

X is DRV8825, confirmed by the user. Y/Z remain TMC2209 pending any separate hardware correction. Minimum homing inputs are X PC0, Y PC1, Z PC2; all are active-low and all home directions are-1. Max endstop pins remain disabled. PWM input remains disabled. USE_PROBE_FOR_Z_HOMING is now disabled: Z homes against PC2, not PA4. The PA4 fixed probe configuration remains for existing bed-leveling features, and Z_SAFE_HOMING/safe XY140,140 is retained as in the working copy. For Z-only homing, XY must satisfy the existing safe-homing requirements.

Verify M119: x_min/y_min/z_min should be open when released and TRIGGERED when the corresponding switch is pressed. G28 X/Y/Z are the homing commands. No physical switch, direction or motion test was performed by this software build. Latest firmware overwrites the same files in builds/.

## Current homing configuration - 2026-12-30

The former X-max connector (PC0) is now X-min. PWM_SOLENOID_TRIGGER is disabled so PC0 has one owner and G28 is enabled. Y-min is PC1; Z-min is PC2; all physical max endstop pins are disabled (-1). X/Y/Z home direction is -1. Endstop hit polarity stays LOW. Existing Z probe on PA4, USE_PROBE_FOR_Z_HOMING and Z_SAFE_HOMING remain: G28 Z/all still require the working probe and safe XY positioning. Use G28 X for X-only homing. M119 should report x_min rather than x_max; verify the switch reports open when released and TRIGGERED when pressed before homing.

PC0 no longer accepts ArduPilot PWM triggers and no longer starts the solenoid timed sequence. Manual solenoid G-codes remain available. The PWM signal-loss watchdog is inactive with that feature disabled. Movement without homing remains allowed; existing software travel limits remain enabled (they are distinct from physical max endstop inputs). X remains A4988, motion Cartesian, and only the primary Z motor is configured. Firmware outputs are overwritten in builds/. No physical homing/endstop test has been run by this build process.

Current firmware files: builds/ (fixed filenames, replaced on every build).

Build and package validation passed; physical installation/USB upload remain untested. Do not flash an application-only image at address0x08000000. The bootloader-aware application starts at0x08020000. The standalone Marlin environment remains available.

This uses the official ArduPilot bootloader/PX4 upload protocol with a custom board definition. Private local board ID60000 is not an upstream board allocation. The application remains Marlin with PC0 PWM sequence support.

Build bootloader (existing Ubuntu24.04 WSL tools): run scripts/prepare-wsl.sh, then scripts/build-bootloader-wsl.sh from the project root inside WSL. Upstream commit is pinned in board.json. prepare uses the downloaded official vendor checkout as a Git object source. The isolated Linux build path avoids Windows path length and space limitations. The build script includes a narrow recorded fix for upstream Waf's missing bin group in bootloader-only builds.

Build application: use PlatformIO environment STM32H743Vx_spc_px4. Use scripts/firmware.py package --bin APPLICATION.bin --elf APPLICATION.elf --out firmware.apj. It rejects wrong vectors, addresses and flash bounds. scripts/firmware.py verify firmware.apj checks metadata, hash and protocol CRC. scripts/firmware.py combine --bootloader bootloader.bin --apj firmware.apj --out initial-install.bin creates the initial image for address0x08000000.

Initial install requires SWD or STM32 ROM DFU. Bootloader and combined-image software checks passed. Physical installation and USB upload have not been tested. Back up the existing flash before initial installation.

After installation: run python bootloader/scripts/uploader.py --port COM9,COM10 firmware.apj and reset the board during detection; select the actual bootloader COM port (which may differ from Marlin COM9). Alternatively M997 resets Marlin to open the five-second bootloader window. Close other serial monitors. The uploader speaks the PX4 protocol, not G-code. Never bypass a board ID mismatch using --force. Python requires pyserial.

Flash map: bootloader0x08000000..0x0801FFFF; application0x08020000..0x0807FFFF. The bootloader configures PA10/PE1/PB11 LOW, PC0 input without internal pulls, USB PA11/PA12, and25MHz HSE. Reset-time levels before GPIO initialization depend on board hardware. No physical solenoid switching is part of build validation.

Licensing: uploader.py retains upstream PX4 BSD copyright/license text. Bootloader source is ArduPilot GPLv3-or-later; retain upstream COPYING.txt and exact source revision/patches with distributed binaries. No upstream PR or publication has been made.

## First installation with STM32CubeProgrammer

1. Disconnect solenoid loads and keep PWM low. Connect SWD (SWDIO PA13, SWCLK PA14, GND and target voltage reference) using the board pinout.
2. Connect STM32CubeProgrammer to the target. Read the existing512KiB flash starting at0x08000000 and save a backup before writing.
3. Select builds/initial-install.bin. Program at0x08000000 with verification enabled. This replaces the existing firmware and installs both bootloader and offset application.
4. Reset. During the five-second bootloader window, check for USB VID1209/PID5741 and product SmartPrintCoreH7x-BL. After handoff, Marlin USB should return. Check M115 and M119 without actuating outputs.
5. Test an application update with uploader.py using firmware.apj and a reset. A successful real transfer must include erase, program and verify; a successful build or APJ parse alone does not prove USB uploading works.

A ROM-DFU first install is an alternative only if the board's BOOT0/reset wiring and supported USB ROM path are confirmed. Never write a raw application BIN to0x08000000 after bootloader installation. Future application updates use firmware.apj; do not upload initial-install.bin through uploader.py.

Historical artifacts are under records/usb-bootloader/2026-12-02-01/artifacts; current deliverables are always in builds/: bootloader.bin/.elf, application.bin/.elf, firmware.apj and initial-install.bin. bootloader-source.tar.gz preserves the native source tree and pinned modules; upstream-changes.patch records the Waf and25MHz type2 clock fixes. GPL license is included in that source archive. Application offset leaves393216bytes; bootloader total flash usage18204bytes. Physical behavior remains unverified.

USB handoff correction: iteration2026-12-02-03 contains a rebuilt bootloader and initial-install.bin. Board-specific changes validate stack/Thumb vectors before leaving USB, then reset interrupt masks, CONTROL, pending interrupts, SysTick and MPU before entering Marlin. Software build/layout checks pass; the user-reported USB failures require physical retesting. Earlier installation image is superseded for this issue.

## ArduPilot-compatible reboot request

The bootloader-aware environment STM32H743Vx_spc_px4 now accepts unsigned MAVLink1/2 COMMAND_LONG command246 (MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN), param1=3. Target system0 (broadcast) or1 and target component0 or1 are accepted. This matches uploader.py's reboot packets. Valid CRC is required. Wrong targets/commands, corrupt packets and signed MAVLink2 frames do not request reboot. This is a reboot-command receiver, not a complete MAVLink flight controller; no heartbeat, telemetry or COMMAND_ACK service is provided.

Before reset the firmware disables all three solenoids, enables backup-register access, writes ArduPilot RTC_BOOT_HOLD to RTC BKP0R and resets. The corrected bootloader reads this marker and holds its update mode. USB and UART G-code input paths accept the request. Existing M997 remains a plain reset command. Bootloader-aware firmware and a matching installed bootloader are required. Physical command-triggered reboot/USB upload remains untested.

Current delivery folder is builds/. The same bootloader.bin, application.bin, firmware.apj, initial-install.bin and uploader.py files are overwritten on publication. Logs and dated journals remain in records/usb-bootloader; no per-build delivery folders are created. Run python bootloader/scripts/publish-build.py after building to validate/package/publish. Use initial-install.bin at0x08000000 for the initial corrected bootloader installation; thereafter use python builds/uploader.py --port COM9,COM10 builds/firmware.apj (replace COM9 with the actual port).

Windows may assign different COM numbers to Marlin and the bootloader. Pass both explicitly, e.g. --port COM9,COM10 (replace them with the actual firmware and bootloader numbers). The uploader scans both; do not use COM* on Windows because this version only expands wildcard patterns on Unix. Close both serial monitors before uploading. A fixed single COM number will not follow the board to a different COM port.

Timing update2026-12-10: the PWM-triggered sequence is S0 ON10seconds, both OFF2seconds, S1 ON10seconds, both OFF. This changes the two activation durations only. Loss-of-signal handling and low-before-trigger behavior remain. Current images are overwritten in builds/.
