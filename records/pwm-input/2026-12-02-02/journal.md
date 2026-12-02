# PC0 PWM sequence implementation - 2026-12-02
Status: IN PROGRESS.
User approved PC0 and full S0 2s / off 2s / S1 2s / off sequence. Input is ordinary servo PWM, not DShot. Implementation will require low before trigger, ignore repeated high, and abort with S0/S1 off on loss. Board connector electrical circuit is not yet verified. No physical actuator test planned in software build validation.

Implementation/test journal:
- Initial source-edit script stopped before making changes due an encoding error; retried using UTF-8 explicitly.
- Build attempts01,02,03 interrupted during repeated TMCStepper archive extraction. Inspection showed PlatformIO's pre-feature dependency installer deletes the library directory when effective lib_deps is empty. The board now declares its same three active dependencies explicitly; cached TMC source restored with the pre-existing verified recovery script. Source archive SHA256 d6dbfb66ea8857790c1b83c9bcdc71cd60533199db2ef4a8bd96cf019e64a1d8.
- Build04 compiled but FAILED to link: new module not included in Marlin's feature source filter. Added PWM_SOLENOID_TRIGGER entry to ini/features.ini. No failed build is a flash artifact.
- Compile-time test01 FAILED due an incorrect relative include path, preserved. Test02 passed six assertions after path correction. Test03 passed seven assertions after adding threshold/timeout boundary cases. These assertions execute the production C++ state machine in the compiler, not a separately rewritten model.
- PC0 ownership is released from X endstop; G28 rejects all homing in this mode. Interrupt captures timestamps only. Main-loop task drives existing native digital solenoid functions. USB manual commands cancel an active run before applying their action; idle manual outputs retain independence. Stop/kill turn S0/S1 off. S2 unchanged.
- Voltage/conditioning at the physical connector remains unverified. No autopilot output selection, electrical measurement, physical PWM capture or actuator sequence test performed. Idle latency is not a hard-real-time guarantee; long blocking operations can delay transitions/abort.

Final: build05 SUCCESS; incremental confirmation SUCCESS/native exit0. Seven assertions passed. BIN/ELF/source snapshot/checksums saved. No physical tests. See result.md for numerical build results and artifact hash.
