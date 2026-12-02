# Run Manual

Build and upload are separate operations. This task builds firmware; it does not upload it.

The existing environment STM32H743Vx_spc actually selects STM32H723ZET6, ST-Link, flash offset 0 and flash address 0x08000000. Check the actual board MCU and use the established upload procedure.

After installing this firmware, send each solenoid command from the serial G-code console or a G-code file. See User-Manual.md for the full command table. No new UI is needed; the existing G-code interface is the control interface.

Startup: firmware BOARD_PREINIT drives PA10, PE1 and PB11 LOW. Normal operation uses M380 S0/1/2 for ON and M381 S0/1/2 for OFF. Each output is independent. There is no automatic pulse timer. To shut down normally, send all three OFF commands before disconnecting.

The native manual-solenoid feature does not participate in the existing M112 heater shutdown. Emergency de-energization requires cutting actuator power. This build has not been flashed or physically tested.
