# Build result

Date: 2026-12-02 (Asia/Calcutta)
Status: SUCCESS, attempt 02, exit code 0.
Command: PlatformIO 6.2.0 run -e STM32H743Vx_spc.
Source: b62ae9f62a824575410bb1894df7559a367976ac; no firmware source/configuration changes.

- Target: BOARD_SMARTPRINTCOREH7X; environment STM32H743Vx_spc; board marlin_STM32H723ZE; MCU STM32H723ZET6.
- RAM: 34,712 / 577,536 bytes (6.0%).
- Flash: 250,996 / 524,288 bytes (47.9%).
- Build duration: 337.91 seconds.
- BIN file size: 251,848 bytes (file size differs from PlatformIO flash usage).
- Build succeeded with two existing configuration warnings: disable MARLIN_DEV_MODE for a final build; long and int are the same size on this platform. MARLIN_DEV_MODE remains enabled at Configuration_adv.h:4645. No compiler errors.
- No upload, runtime test, hardware output measurement or screenshots performed.
- Existing firmware does not satisfy all-heaters-on/off-only; see inspection.md.

Durable local artifacts (excluded from Git, covered by SHA256SUMS.txt):
- artifacts/firmware.bin
- artifacts/firmware.elf

Original build output: .pio/build/STM32H743Vx_spc/firmware.bin and firmware.elf.
Attempt 01 failed due to sandbox access to shared PlatformIO files; its log/result are retained.
