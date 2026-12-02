# Iteration journal

2026-12-02 (Asia/Calcutta)
- Inspected configuration, board pins, conditional macros and temperature scheduler.
- Result: all-on/off requirement is not met; see inspection.md.
- Existing user change: .vscode/extensions.json; excluded from task commits.
- No hardware connected/operated by this task. No oscilloscope tests run.
- Build attempt 01: command is PlatformIO run -e STM32H743Vx_spc; inputs preserved in inputs/. Status: running.
- Build attempt 01 failed before compilation: sandbox denied access to the shared PlatformIO platforms.lock/cache. Log retained. Retrying with elevated sandbox access.
- Attempt 02 installed TMCStepper 0.8.8, Adafruit NeoPixel 1.12.5 and U8glib-HAL 0.5.4 and reached firmware compilation. Toolchain/framework versions are recorded in the build log.
- Attempt 02 succeeded: exit 0, 337.91 seconds; flash 250996/524288 bytes, RAM 34712/577536 bytes. Copied BIN and ELF outside the .pio cache into artifacts/. No upload or hardware testing performed.
- Final log review found two compiler warnings from existing MARLIN_DEV_MODE: disable it for a final build, and long/int have the same size. No firmware settings changed. Initial sandboxed Git staging was denied at .git/index.lock; retrying with repository write access.
