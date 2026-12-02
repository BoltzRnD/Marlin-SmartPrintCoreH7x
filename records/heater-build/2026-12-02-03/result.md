# USB-enabled solenoid build result

2026-12-02 (Asia/Calcutta). Build attempt 01: SUCCESS, exit code 0, 241.41 seconds.

- Source base: 501edac536; one firmware change, SERIAL_PORT_2=-1 enabled. Exact patch and configuration snapshots retained.
- Environment: STM32H743Vx_spc; actual MCU STM32H723ZET6 / marlin_STM32H723ZE.
- Flash: 241316 / 524288 bytes (46.0%).
- RAM: 34752 / 577536 bytes (6.0%).
- Existing MARLIN_DEV_MODE and long/int-size warnings remain; no build errors.
- USB CDC and existing UART2 G-code interfaces configured; original digital solenoid settings preserved. Configuration validation passed.
- Windows COM9 driver status: Started. COM9 opened successfully with both DTR low/high, but pre-flash M115/M105 returned zero bytes. Probe JSON files preserve commands, timing parameters and raw responses. Ports closed after testing.
- PnP inspection detected the STM32 virtual COM device but no ST-Link programmer in the connected device listing. No upload was attempted.
- Corrected firmware has NOT been flashed, so communication restoration is NOT VERIFIED. Exact currently running firmware version is unknown because M115 did not respond.

Durable local products: artifacts/firmware.bin and artifacts/firmware.elf, excluded from Git but covered by SHA256SUMS.txt. This iteration supersedes iteration 02 for USB G-code use.

Build used isolated PLATFORMIO_BUILD_DIR=.pio-solenoid/build and PLATFORMIO_LIBDEPS_DIR=.pio-solenoid/libdeps, as documented in Build-Manual.md.

Required next hardware step: install this image using the board's established flashing method, reconnect the USB serial port, send M115 with newline and verify a firmware information/ok response. Use 250000 baud, 8N1, no flow control, DTR enabled if the terminal exposes it. No actuator commands are needed for the communication test.
