# Build Manual

From the repository root, run:

```powershell
& "$env:USERPROFILE/.platformio/penv/Scripts/platformio.exe" run -e STM32H743Vx_spc
```

Build products appear under .pio/build/STM32H743Vx_spc. Preserve the log and copy the final binaries into a new records/heater-build iteration. A successful compilation is not a hardware test.

Build archive: records/heater-build/2026-12-02-01. Attempt 01 could not access PlatformIO's shared cache within the sandbox; attempt 02 uses the same command with that access enabled. Keep both logs.

The environment name contains H743, but its board JSON selects STM32H723ZET6. Do not change MCU or upload offsets without checking the actual hardware.

Latest result: 2026-12-02 attempt 02 passed; flash 250996 bytes, RAM 34712 bytes. Durable BIN/ELF files are in records/heater-build/2026-12-02-01/artifacts/. See result.md and SHA256SUMS.txt there.

The successful build retains existing MARLIN_DEV_MODE and emits its final-build warning plus a long/int-size warning. See the full build log.
