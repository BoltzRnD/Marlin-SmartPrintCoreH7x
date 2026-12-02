# USB communication follow-up

2026-12-02 (Asia/Calcutta)
Source: eee66645e1 (USB-enabled solenoid firmware).

- Re-enumerated connected devices. Same COM9 STMicroelectronics USB CDC device is present, serial 344634423132, driver Started.
- Read-only probe at 250000 baud with DTR on opened successfully, sent M115/M105 and received zero bytes. Port closed after probe. No actuator commands, resets or flashing performed.
- No ST-Link in connected-device listing. dfu-util 0.11 -l exited 0 and listed no DFU devices.
- Rechecked ready BIN: records/heater-build/2026-12-02-03/artifacts/firmware.bin, 242172 bytes. Configured upload method is ST-Link at flash base 0x08000000; board definition is STM32H723ZE despite environment name.
- Previous goal turn made progress by diagnosing the missing USB G-code route, building and committing the corrected firmware. This turn revalidated the outstanding hardware state.
- Remaining requirement: install the corrected image and receive M115/M105 replies over USB. Installation is not verified and no available programmer/DFU connection was detected. Asked user whether they will flash the BIN or connect ST-Link. Awaiting user action; no upload authorization inferred from silence.
