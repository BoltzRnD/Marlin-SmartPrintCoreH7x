# Developer Manual

## Current driver and Z-homing correction - 2026-12-30

X is DRV8825, confirmed by the user. Y/Z remain TMC2209 pending any separate hardware correction. Minimum homing inputs are X PC0, Y PC1, Z PC2; all are active-low and all home directions are-1. Max endstop pins remain disabled. PWM input remains disabled. USE_PROBE_FOR_Z_HOMING is now disabled: Z homes against PC2, not PA4. The PA4 fixed probe configuration remains for existing bed-leveling features, and Z_SAFE_HOMING/safe XY140,140 is retained as in the working copy. For Z-only homing, XY must satisfy the existing safe-homing requirements.

Verify M119: x_min/y_min/z_min should be open when released and TRIGGERED when the corresponding switch is pressed. G28 X/Y/Z are the homing commands. No physical switch, direction or motion test was performed by this software build. Latest firmware overwrites the same files in builds/.

## Current homing configuration - 2026-12-30

The former X-max connector (PC0) is now X-min. PWM_SOLENOID_TRIGGER is disabled so PC0 has one owner and G28 is enabled. Y-min is PC1; Z-min is PC2; all physical max endstop pins are disabled (-1). X/Y/Z home direction is -1. Endstop hit polarity stays LOW. Existing Z probe on PA4, USE_PROBE_FOR_Z_HOMING and Z_SAFE_HOMING remain: G28 Z/all still require the working probe and safe XY positioning. Use G28 X for X-only homing. M119 should report x_min rather than x_max; verify the switch reports open when released and TRIGGERED when pressed before homing.

PC0 no longer accepts ArduPilot PWM triggers and no longer starts the solenoid timed sequence. Manual solenoid G-codes remain available. The PWM signal-loss watchdog is inactive with that feature disabled. Movement without homing remains allowed; existing software travel limits remain enabled (they are distinct from physical max endstop inputs). X remains A4988, motion Cartesian, and only the primary Z motor is configured. Firmware outputs are overwritten in builds/. No physical homing/endstop test has been run by this build process.

Inspect Configuration.h, Configuration_adv.h, the SmartPrintCoreH7x pins header and temperature.cpp together. A digital GPIO write can still be part of software PWM. Do not infer on/off-only control from a pin definition.

Keep the architecture fixed without user consent. Complete Project-Tasklist.md sequentially. Archive each test/build attempt with inputs, source revision, log, results and SHA256 manifest. Commit only changes belonging to this task; preserve pre-existing user edits.

## Manual solenoid configuration (2026-12-02)

- Configuration_adv.h enables MANUAL_SOLENOID_CONTROL; EXT_SOLENOID remains disabled to avoid tool-change switching.
- SOL0=PA10, SOL1=PE1, SOL2=PB11 in the board pins header. BOARD_PREINIT drives all three LOW in push-pull GPIO output mode.
- Remove FAN3, HEATER_0 and HEATER_CHAMBER assignments. TEMP_SENSOR_0=0 means HOTENDS=0 in this Marlin version while EXTRUDERS=1 preserves its motor. TEMP_SENSOR_CHAMBER=0 and disabled CHAMBER_FAN remove chamber ownership. PIDTEMP is disabled explicitly.
- Native solenoid.cpp uses OUT_WRITE with HIGH/LOW; STM32 fastio.h sets GPIO OUTPUT and writes the BSRR register. It does not call PWM functions.
- M380/M381 use S as a zero-based solenoid index. Bare M381 is not all-off under MANUAL_SOLENOID_CONTROL. In the earlier non-PWM build these outputs remain latched through host disconnects and are not shut off by existing M112 heater handling.
- The bed PB0 control is retained. Direct-pin M42 control stays disabled.

Validation is in records/heater-build/2026-12-02-02: compiler macro dump, validation script/result, diff, build log, binaries and SHA256 manifest. No hardware tests are represented as passing.

## Native USB routing

SERIAL_PORT=2 selects hardware UART2, not native USB. SERIAL_PORT_2=-1 enables USB CDC as the second G-code interface. STM32 HAL.h maps that configuration to MYSERIAL2=MSerialUSB. Windows USB enumeration alone does not prove Marlin routes G-code through USB. Probe with read-only M115/M105 and preserve raw responses. Do not change solenoid states to test serial communications.

## PC0 input implementation

PWM_SOLENOID_TRIGGER in Configuration_adv.h reserves PC0, sets X_STOP_PIN=-1, exempts only the X endstop availability check, and rejects G28 before any motion. Do not remove the G28 guard while that exemption is enabled. The feature module captures CHANGE edges via STM32 EXTI0 and micros(), with no solenoid writes or serial output in the ISR. Atomic snapshots feed pwm_solenoid_sequence.h, then the normal idle task applies stage changes with break-before-make. Unsigned arithmetic handles micros rollover. Missing capture samples cancel/disarm rather than asserting a consecutive pulse sequence.

Manual M380/M381 cancel a running sequence before applying their command; stop/kill force S0/S1 off. S2 stays independent. PWM loss controls active PWM sequences, not idle USB manual outputs. The existing architecture baseline stays fixed; see Application-Architecture-PWM-Input.md for the user-approved extension. Static-assert tests compile the production state machine in C++14 and are preserved in iteration02. These do not validate connector electronics, ISR timing, waveform accuracy or physical solenoid switching.

PC0 uses SET_INPUT (GPIO_NOPULL). Do not re-enable internal pulls if accepting 5V PWM; see DS13313 Rev5 p127 note7. attachInterrupt preserves PUPDR. Source inspection and native snapshots are archived in pwm-input iteration03.

## PX4-compatible USB bootloader

See [bootloader build, installation and update instructions](../../bootloader/README.md). Use STM32H743Vx_spc_px4 for the application at0x08020000; the existing standalone target remains at0x08000000. Initial-install.bin contains both bootloader and application and is installed at0x08000000 through SWD/confirmed ROM DFU. Later USB updates use firmware.apj and bootloader/scripts/uploader.py, with matching private board ID60000. Builds/package checks passed; physical boot and USB update have not been tested. Do not confuse the two image types.

Current USB build files are in builds/ and overwritten in place. The bootloader-aware application accepts CRC-checked MAVLink1/2 COMMAND_LONG command246, param1=3, target system0/1, component0/1 to reboot and hold in the ArduPilot bootloader. See bootloader/README.md for limitations, commands and installation. Physical reboot/upload testing remains pending.

Timing update2026-12-10: the PWM-triggered sequence is S0 ON10seconds, both OFF2seconds, S1 ON10seconds, both OFF. This changes the two activation durations only. Loss-of-signal handling and low-before-trigger behavior remain. Current images are overwritten in builds/.

## Motion configuration update - 2026-12-30

X driver is A4988. Z2/Z3/Z4 driver definitions and automatic multi-Z alignment are disabled; only the primary Z motor remains configured. COREXY is disabled, selecting ordinary Cartesian motion. Endstop/probe HIT_STATE settings are LOW (active-low). NO_MOTION_BEFORE_HOMING and HOME_AFTER_DEACTIVATE are disabled, permitting G0/G1 before homing. PC0/X-endstop remains the PWM sequence input; G28 remains blocked by that feature. No physical motor/endstop test has been performed.

Existing steps-per-unit are retained; an A4988's physical microstep selection must match them. X current is set on the A4988 hardware, not by TMC UART commands. Existing software travel limits remain enabled. For a deliberate bench jog without homing, M211 S0 temporarily disables those limits; G91 selects relative moves, G1 X5 F300 moves X5mm, and G1 X-5 F300 returns. Restore G90 and M211 S1 afterward. These are instructions only, not commands executed on hardware. M119 reports the configured endstop states and PWM input.

Latest firmware is overwritten in builds/firmware.apj and builds/initial-install.bin. The APJ is for an already-installed matching bootloader; initial-install.bin is installed at0x08000000 through SWD/confirmed ROM DFU.
