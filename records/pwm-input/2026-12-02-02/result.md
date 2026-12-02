# PC0 PWM sequence build result

Software build: PASS. Physical PWM and actuator testing: NOT RUN.

- Target STM32H743Vx_spc / STM32H723ZET6, unchanged flash base 0x08000000.
- Build05 passed. Final incremental confirmation passed with explicit native exit code0; no dependency reinstall. Earlier wrapper reported exit1 despite successful build05 log; final confirmation resolves that ambiguity.
- Flash240172/524288 bytes; RAM34800/577536 bytes.
- BIN SHA256: 6ed753fe91ffd6f3be75fd560507e8e791d8b62ad42664d39fabc8e4d99a0a64
- Seven compile-time assertions passed on production state logic, covering startup, debounce, timing, no repeat, rearm, lost/invalid signal, stopped state, micros rollover, delayed servicing and threshold boundaries.
- Linked-symbol evidence confirms capture/init/tick/cancel/report and G28/M119 functions in final ELF.
- Existing MARLIN_DEV_MODE and long/int warnings retained; not represented as new failures.

The artifact is artifacts/firmware.bin; ELF and exact native source snapshot ZIP are retained beside it. No flashing or physical output test performed. M119 is the read-only input diagnostic. Detailed wiring/use is in docs/project/User-Manual.md. Input conditioning/voltage must be verified before connection. Full 2s/2s/2s sequence begins only after three low pulses then three high pulses. Startup high does not fire. Loss cancels an active sequence after250ms plus main-loop servicing latency. X endstop is released; G28 is disabled.
