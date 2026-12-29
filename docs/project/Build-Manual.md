# Build Manual

From the repository root, use the existing SmartPrintCoreH7x environment. It is named STM32H743Vx_spc but selects STM32H723ZET6 (marlin_STM32H723ZE); preserve that existing MCU/flash definition unless the hardware is checked.

For an isolated build that avoids VS Code project-init dependency conflicts:
```powershell
$env:PLATFORMIO_LIBDEPS_DIR = Join-Path (Get-Location) '.pio-solenoid/libdeps'
$env:PLATFORMIO_BUILD_DIR = Join-Path (Get-Location) '.pio-solenoid/build'
& "$env:USERPROFILE/.platformio/penv/Scripts/platformio.exe" run -e STM32H743Vx_spc
```

Products appear under .pio-solenoid/build/STM32H743Vx_spc. The usual command without these overrides uses .pio/build/STM32H743Vx_spc. Use the new solenoid artifact from iteration 2026-12-02-02; the earlier iteration 01 contains the original heater/PWM firmware.

Archive every attempt in records/heater-build with its log, exact inputs, source patch/revision, available binaries and SHA256SUMS.txt. Keep failed attempts. Archive BIN and ELF files outside the temporary PlatformIO directories.

This task does not upload firmware or test hardware. The existing MARLIN_DEV_MODE remains enabled and produces its final-build warning plus the long/int-size warning.

Dependency recovery for iteration 02 is recorded in dependency-repair.log and dependency-isolated-preparation.log. repair_dependency.py describes the first full ZIP repair; prepare_isolated_dependency.py describes the isolated source extraction (docs/examples omitted). The intact configured TMCStepper source ZIP is retained under iteration 02 artifacts. A successful build is separate from electrical validation.

Latest build: iteration 2026-12-02-02 attempt 03 passed; flash 240072 bytes (45.8%), RAM 34548 bytes (6.0%). BIN/ELF and the intact TMC source ZIP are preserved in that iteration's artifacts folder.

USB correction: use records/heater-build/2026-12-02-03/artifacts/firmware.bin. Build passed with native USB plus UART2, flash 241316 bytes (46.0%), RAM 34752 bytes (6.0%). Previous iteration 02 did not enable USB G-code routing. The new image has not been flashed or verified on COM9.

PW-Link firmware: records/pwlink-android/2026-12-02-01/artifacts/firmware.bin (UART2 57600 + USB; PA10 USB-ID conflict removed). Build passed. This new image still requires flashing before the bridge's serial baud matches.

## PC0 PWM sequence firmware

Build the same STM32H743Vx_spc environment with the existing isolated paths shown above. The active libraries are now explicitly listed for this board in ini/stm32h7.ini; this prevents PlatformIO deleting dynamically discovered libraries before each build. An interrupted TMCStepper unpack can be repaired using the verified archived recovery script records/heater-build/2026-12-02-02/prepare_isolated_dependency.py under PlatformIO's Python environment. No dependency versions were intentionally changed.

PWM state tests: compile records/pwm-input/2026-12-02-02/sequence_tests.cpp with arm-none-eabi-g++ -std=c++14 -Wall -Wextra -Werror -c. Its seven static assertions evaluate the actual production state machine. Archive the resulting object and compiler exit/log. Iteration02 contains the firmware build logs, tests, BIN/ELF, source inputs, patch and checksum manifest. Build success is separate from flashing and physical testing.

Latest PWM artifact: records/pwm-input/2026-12-02-03/artifacts/firmware.bin. This rebuild removes the PC0 internal pulldown for compliance with the MCU 5V digital-input conditions. Build passed; physical connector compatibility remains unverified.

## PX4-compatible USB bootloader

See [bootloader build, installation and update instructions](../../bootloader/README.md). Use STM32H743Vx_spc_px4 for the application at0x08020000; the existing standalone target remains at0x08000000. Initial-install.bin contains both bootloader and application and is installed at0x08000000 through SWD/confirmed ROM DFU. Later USB updates use firmware.apj and bootloader/scripts/uploader.py, with matching private board ID60000. Builds/package checks passed; physical boot and USB update have not been tested. Do not confuse the two image types.

Current USB build files are in builds/ and overwritten in place. The bootloader-aware application accepts CRC-checked MAVLink1/2 COMMAND_LONG command246, param1=3, target system0/1, component0/1 to reboot and hold in the ArduPilot bootloader. See bootloader/README.md for limitations, commands and installation. Physical reboot/upload testing remains pending.

2026-12-30 motion update: STM32H743Vx_spc_px4 build passed with X A4988, Cartesian, single Z, active-low endstops and no homing prerequisite. Current artifacts overwritten in builds/. Build/source checks archived in records/motion-update-* and records/build-motion-update.log. Physical motor/endstop test not performed.
