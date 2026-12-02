# Build result - digital solenoid firmware

2026-12-02 (Asia/Calcutta). Attempt 03: SUCCESS, exit code 0, 294.49 seconds.

- Environment: STM32H743Vx_spc, BOARD_SMARTPRINTCOREH7X.
- Existing actual MCU target: STM32H723ZET6 / marlin_STM32H723ZE.
- Flash: 240072 / 524288 bytes (45.8%).
- RAM: 34548 / 577536 bytes (6.0%).
- Existing MARLIN_DEV_MODE final-build warning and long/int-size warning remain. No compilation errors in successful build.
- Base Git revision: 516ea1a2c8; exact changes in firmware-changes.patch and input snapshots.
- Native solenoid feature and M380/M381 handlers compiled; linked symbols saved in solenoid-linked-symbols.txt.
- Configuration validation: PASS; each requested pin has only its SOLn owner; former PWM/heater owners disabled; E motor and bed PB0 retained; GPIO path and startup-low initialization checked.
- Hardware waveform, wiring polarity, startup transients and command execution: NOT TESTED. Firmware NOT UPLOADED.

PA10 = channel 0; PE1 = channel 1; PB11 = channel 2.
M380 S0/S1/S2 selects one channel ON (HIGH). M381 S0/S1/S2 selects one channel OFF (LOW).
Send all three indexed OFF commands for all-off. Bare M381 does not mean all-off in manual mode.
These are latched outputs with no automatic timeout; native M112 and host disconnect do not turn them off.

Build command used:
```powershell
$env:PLATFORMIO_LIBDEPS_DIR = Join-Path (Get-Location) '.pio-solenoid/libdeps'
$env:PLATFORMIO_BUILD_DIR = Join-Path (Get-Location) '.pio-solenoid/build'
& "$env:USERPROFILE/.platformio/penv/Scripts/platformio.exe" run -e STM32H743Vx_spc
```

Attempts 01 and 02 failed during TMCStepper package installation, before compilation. Concurrent VS Code project init shared the normal dependency directory; attempt 02 logged file-copy errors. Attempt 03 isolated directories and completed. Automatic review rejected process termination; no processes were stopped. All attempt logs are retained.

Durable local products (Git-excluded, SHA256 indexed): artifacts/firmware.bin, artifacts/firmware.elf, artifacts/TMCStepper-marlin-2.1.3.x.zip. Source ZIP is intact; its SHA256 is d6dbfb66ea8857790c1b83c9bcdc71cd60533199db2ef4a8bd96cf019e64a1d8.

Original build output: .pio-solenoid/build/STM32H743Vx_spc. Earlier iteration 01 is the old heater/PWM firmware; use this iteration 02 BIN for solenoids.
