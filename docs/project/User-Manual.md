# Solenoid User Manual

## Current driver and Z-homing correction - 2026-12-30

X is DRV8825, confirmed by the user. Y/Z remain TMC2209 pending any separate hardware correction. Minimum homing inputs are X PC0, Y PC1, Z PC2; all are active-low and all home directions are-1. Max endstop pins remain disabled. PWM input remains disabled. USE_PROBE_FOR_Z_HOMING is now disabled: Z homes against PC2, not PA4. The PA4 fixed probe configuration remains for existing bed-leveling features, and Z_SAFE_HOMING/safe XY140,140 is retained as in the working copy. For Z-only homing, XY must satisfy the existing safe-homing requirements.

Verify M119: x_min/y_min/z_min should be open when released and TRIGGERED when the corresponding switch is pressed. G28 X/Y/Z are the homing commands. No physical switch, direction or motion test was performed by this software build. Latest firmware overwrites the same files in builds/.

## Current homing configuration - 2026-12-30

The former X-max connector (PC0) is now X-min. PWM_SOLENOID_TRIGGER is disabled so PC0 has one owner and G28 is enabled. Y-min is PC1; Z-min is PC2; all physical max endstop pins are disabled (-1). X/Y/Z home direction is -1. Endstop hit polarity stays LOW. Existing Z probe on PA4, USE_PROBE_FOR_Z_HOMING and Z_SAFE_HOMING remain: G28 Z/all still require the working probe and safe XY positioning. Use G28 X for X-only homing. M119 should report x_min rather than x_max; verify the switch reports open when released and TRIGGERED when pressed before homing.

PC0 no longer accepts ArduPilot PWM triggers and no longer starts the solenoid timed sequence. Manual solenoid G-codes remain available. The PWM signal-loss watchdog is inactive with that feature disabled. Movement without homing remains allowed; existing software travel limits remain enabled (they are distinct from physical max endstop inputs). X remains A4988, motion Cartesian, and only the primary Z motor is configured. Firmware outputs are overwritten in builds/. No physical homing/endstop test has been run by this build process.

Current firmware repurposes three heater ports as independent digital outputs. HIGH is ON and LOW is OFF. There is no PWM, PID, thermostat, automatic timeout or automatic tool-change switching on these outputs.

| Port | Solenoid index | ON | OFF |
| --- | --- | --- | --- |
| PA10 (heater 1) | 0 | M380 S0 | M381 S0 |
| PE1 (heater 2) | 1 | M380 S1 | M381 S1 |
| PB11 (heater 3) | 2 | M380 S2 | M381 S2 |

All three initialize LOW/OFF when firmware setup begins. State remains latched until another command or reset. Reset/before-setup electrical behavior depends on board hardware and has not been measured.

Always specify S. With MANUAL_SOLENOID_CONTROL, bare M381 selects the active tool index (normally 0); it does not turn off all outputs.

Turn all three OFF:
```gcode
M381 S0
M381 S1
M381 S2
```

Example: pulse PA10 on for 100 milliseconds:
```gcode
M400
M380 S0
G4 P100
M381 S0
```

G4 holds the command queue for the requested time. If switching must follow completion of a motion, send M400 before M380/M381.

Use M380/M381 for these ports. M104/M109, M141/M191 and M106/M107 no longer control them. General M42 pin control remains disabled.

The bed on PB0 retains its previous heater control. Hotend/chamber temperature sensors are disabled; the E motor remains configured. Marlin removes cold-extrusion protection when there is no hotend.

In the earlier non-PWM build, these manual outputs are not automatically turned off by M112 heater/stepper shutdown or a host disconnect. Send the three OFF commands before a normal shutdown; after an emergency halt, G-code cannot be relied upon to turn them off. Use the board's power removal for emergency de-energization.

Commands and source configuration are verified in the build archive. Physical output levels, wiring polarity and timing have not been tested on hardware. The previous firmware inspection is preserved under records/heater-build/2026-12-02-01; current solenoid iteration is 2026-12-02-02.

## USB console

Use the USB-enabled firmware from records/heater-build/2026-12-02-03 after it is flashed. Select the STMicroelectronics USB COM port (COM9 at diagnosis), 250000 baud, no flow control, and newline termination. Test with M115; a working link returns firmware information and ok. M105 queries temperatures. USB and the retained UART2 interface accept the same solenoid commands listed above.

USB communication verified on the actual board on 2026-12-02: COM9, 250000 baud, 8N1, no flow control, DTR enabled; LF or CRLF. M115 and M105 returned valid replies. Close other serial monitors before opening the port.

## PC0 PWM sequence build

Use records/pwm-input/2026-12-02-03/artifacts/firmware.bin after building/flashing. X-endstop signal PC0 is now the PWM input; X homing and G28 are unavailable in this build. Y/PC1 and Z/PC2 are not reassigned. USB and UART2 stay enabled. SOL0/PA10, SOL1/PE1 and SOL2/PB11 remain digital ON/OFF outputs.

Use a standard approximately 50 Hz servo PWM output from ArduPilot (not DShot). A 1000 us command arms; a 2000 us command triggers. Three consecutive valid pulses are required for each. Full cycle: S0 ON for 10 seconds, S0 OFF and wait 2 seconds, S1 ON for 10 seconds, S1 OFF. Holding high never repeats. After completion, command low again before the next high. A low command during the sequence does not queue another run. Keep PWM present throughout the sequence.

Valid pulse range: 900-2100 us; accepted period: 10000-30000 us. Low threshold <=1200 us; high threshold >=1800 us; middle pulses do not trigger. Invalid pulses, loss of valid pulses for over 250 ms, detected dropped capture samples, or firmware stop abort the PWM run and turn S0/S1 OFF. S2 is unaffected. Startup requires low first.

Board electrical interface is not verified from a schematic. Confirm signal voltage, connector pinout and input conditioning before connecting. Use a verified compatible 3.3 V logic signal and shared GND; do not put the servo rail supply on PC0. Do the first input checks with solenoid loads disconnected. M119 over USB reports last width/period/age, armed flag and stage (0=idle, 1=S0, 2=wait, 3=S1). No received edges reports age 4294967295. M119 is read-only.

M380/M381 remain available. A manual solenoid command cancels an active PWM sequence, switches S0/S1 off, then applies the requested command; a new low/high is required to retrigger. While idle, manual solenoid commands retain independent output behavior. Do not run the Android macro and PWM trigger simultaneously. M112/stop in this build turn S0/S1 off; S2 still requires its own off command or power removal. Manual idle outputs do not acquire a PWM-loss watchdog. Firmware timing is serviced by Marlin idle; long blocking operations can delay transitions and loss handling. Physical waveform and actuator timing are not yet tested.

PC0 voltage check: ST DS13313 Rev5 lists PC0 as FT_ha, a 5V-tolerant digital I/O. Latest iteration03 disables both internal pulls, as required for an above-supply signal. Earlier iteration02 enabled an internal pulldown and is superseded for 5V use. Keep the controller powered while applying 5V; observe supply-dependent limits. Connector conditioning remains unverified. If no suitable board bias exists, use an external weak pulldown (e.g.47k to GND) after checking the circuit. This is a datasheet/source check, not a physical 5V test.

## PX4-compatible USB bootloader

See [bootloader build, installation and update instructions](../../bootloader/README.md). Use STM32H743Vx_spc_px4 for the application at0x08020000; the existing standalone target remains at0x08000000. Initial-install.bin contains both bootloader and application and is installed at0x08000000 through SWD/confirmed ROM DFU. Later USB updates use firmware.apj and bootloader/scripts/uploader.py, with matching private board ID60000. Builds/package checks passed; physical boot and USB update have not been tested. Do not confuse the two image types.

Current USB build files are in builds/ and overwritten in place. The bootloader-aware application accepts CRC-checked MAVLink1/2 COMMAND_LONG command246, param1=3, target system0/1, component0/1 to reboot and hold in the ArduPilot bootloader. See bootloader/README.md for limitations, commands and installation. Physical reboot/upload testing remains pending.

Timing update2026-12-10: the PWM-triggered sequence is S0 ON10seconds, both OFF2seconds, S1 ON10seconds, both OFF. This changes the two activation durations only. Loss-of-signal handling and low-before-trigger behavior remain. Current images are overwritten in builds/.

## Motion configuration update - 2026-12-30

X driver is A4988. Z2/Z3/Z4 driver definitions and automatic multi-Z alignment are disabled; only the primary Z motor remains configured. COREXY is disabled, selecting ordinary Cartesian motion. Endstop/probe HIT_STATE settings are LOW (active-low). NO_MOTION_BEFORE_HOMING and HOME_AFTER_DEACTIVATE are disabled, permitting G0/G1 before homing. PC0/X-endstop remains the PWM sequence input; G28 remains blocked by that feature. No physical motor/endstop test has been performed.

Existing steps-per-unit are retained; an A4988's physical microstep selection must match them. X current is set on the A4988 hardware, not by TMC UART commands. Existing software travel limits remain enabled. For a deliberate bench jog without homing, M211 S0 temporarily disables those limits; G91 selects relative moves, G1 X5 F300 moves X5mm, and G1 X-5 F300 returns. Restore G90 and M211 S1 afterward. These are instructions only, not commands executed on hardware. M119 reports the configured endstop states and PWM input.

Latest firmware is overwritten in builds/firmware.apj and builds/initial-install.bin. The APJ is for an already-installed matching bootloader; initial-install.bin is installed at0x08000000 through SWD/confirmed ROM DFU.
