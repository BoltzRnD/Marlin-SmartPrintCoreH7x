# Application Architecture - USB bootloader extension

User-approved scope on 2026-12-02: add the ArduPilot/PX4-compatible USB bootloader and uploader.py update path for the existing Marlin solenoid firmware. Previous architecture baselines remain unchanged. Keep this extension fixed without user consent.

Normal boot: STM32 reset -> board-specific ArduPilot bootloader -> offset Marlin application. USB update: uploader.py -> bootloader USB CDC -> application flash area only. Initial installation uses SWD or STM32 ROM DFU; USB updates afterward use the PX4 upload protocol. This does not replace Marlin with ArduPilot vehicle firmware.

Flash map (512KiB physical flash):
- 0x08000000..0x0801FFFF: bootloader sector,128KiB reserved.
- 0x08020000..0x0807FFFF: application,384KiB maximum.

Keep the standalone PlatformIO environment unchanged; a separate bootloader-aware environment relocates both the application link address and vector table. A board-specific APJ package carries a matching private board ID and compressed Marlin binary. Do not use an unrelated autopilot board ID or --force to bypass mismatches. A validation script checks vectors, bounds, metadata and image CRC compatibility before delivery.

Bootloader hardware: existing STM32H723ZET6 and25MHz HSE; PA11/PA12 USB with the internal full-speed PHY; no USB-ID role on PA10. PA10,PE1,PB11 are configured push-pull LOW during bootloader operation. PC0 remains a floating digital input with internal pulls off. No WiFi, Android or PWM sequence behavior change is intended. Reset-time electrical states before GPIO initialization are hardware dependent.

Source/build layout: bootloader/hwdef contains the board definition; bootloader/scripts contains reproducible build/package/update commands; ignored bootloader/vendor contains pinned official upstream sources. records/usb-bootloader preserves source versions, build attempts, native artifacts and checksums. Manuals remain under docs/project. Build validation is separate from physical installation/USB verification.

User-requested extension on2026-12-02: the existing G-code serial receive path recognizes the unsigned MAVLink reboot-to-bootloader command through a small per-port CRC-checking decoder. It disables solenoids, writes the existing ArduPilot RTC boot-hold marker and resets. All other G-code behavior stays in the existing parser. Current deliverables are published to fixed builds/ filenames.
