# Solenoid output verification

Date: 2026-12-02. Scope: requested PA10, PE1, PB11 conversion only.

| Pin | Owner | ON (HIGH) | OFF (LOW) |
| --- | --- | --- | --- |
| PA10 | SOL0 | M380 S0 | M381 S0 |
| PE1 | SOL1 | M380 S1 | M381 S1 |
| PB11 | SOL2 | M380 S2 | M381 S2 |

Configuration disables TEMP_SENSOR_0 and TEMP_SENSOR_CHAMBER, PIDTEMP and CHAMBER_FAN; board header removes HEATER_0, HEATER_CHAMBER and FAN3 assignments. Existing Conditionals-1-axes.h produces HOTENDS=0 while preserving EXTRUDERS=1 and its motor. Bed on PB0 remains controlled as before.

MANUAL_SOLENOID_CONTROL uses existing M380_M381.cpp to parse S as a zero-based channel index. EXT_SOLENOID is disabled. Solenoid.cpp passes HIGH/LOW into OUT_WRITE, which STM32 fastio.h implements using GPIO output mode and BSRR writes. No PID, analogWrite, PWM duty or temperature scheduler owns these three pins. BOARD_PREINIT initializes all three LOW.

Compiler preprocessing command (run from repository root):
```powershell
& "$env:USERPROFILE/.platformio/packages/toolchain-gccarmnoneeabi/bin/arm-none-eabi-g++.exe" -D__MARLIN_DEPS__ -DSTM32H7xx -DSTM32H723xx -w -dM -E -x c++ buildroot/share/PlatformIO/scripts/common-dependencies.h | Set-Content -Encoding utf8 records/heater-build/2026-12-02-02/effective-macros.txt
python records/heater-build/2026-12-02-02/validate_configuration.py
```

Result: configuration-validation.log records passing source/configuration checks. This dependency preprocessing omits HAL-specific checks; the full firmware build provides compilation validation.

The requested three outputs are latched digital outputs. No timeout is added. In manual mode M381 without S affects the active index (normally 0), not every output. Send M381 S0, M381 S1 and M381 S2 to turn all off. Existing M112 does not call disable_all_solenoids, so it does not guarantee actuator de-energization. Host disconnects also leave outputs latched. Emergency power removal is separate from G-code control.

No upload, hardware connection, waveform capture, solenoid timing measurement or physical command test was performed. Electrical polarity is assumed active HIGH consistent with the native feature and existing board startup-low design. Behavior before firmware initialization is hardware-dependent.
