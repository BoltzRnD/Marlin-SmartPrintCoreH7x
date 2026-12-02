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
