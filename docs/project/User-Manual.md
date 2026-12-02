# Solenoid User Manual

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

These manual outputs are not automatically turned off by the existing M112 heater/stepper shutdown or a host disconnect. Send the three OFF commands before a normal shutdown; after an emergency halt, G-code cannot be relied upon to turn them off. Use the board's power removal for emergency de-energization.

Commands and source configuration are verified in the build archive. Physical output levels, wiring polarity and timing have not been tested on hardware. The previous firmware inspection is preserved under records/heater-build/2026-12-02-01; current solenoid iteration is 2026-12-02-02.

## USB console

Use the USB-enabled firmware from records/heater-build/2026-12-02-03 after it is flashed. Select the STMicroelectronics USB COM port (COM9 at diagnosis), 250000 baud, no flow control, and newline termination. Test with M115; a working link returns firmware information and ok. M105 queries temperatures. USB and the retained UART2 interface accept the same solenoid commands listed above.

USB communication verified on the actual board on 2026-12-02: COM9, 250000 baud, 8N1, no flow control, DTR enabled; LF or CRLF. M115 and M105 returned valid replies. Close other serial monitors before opening the port.
