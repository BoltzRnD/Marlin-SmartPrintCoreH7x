# USB COM9 diagnosis

2026-12-02 (Asia/Calcutta)

COM9 enumerates as STMicroelectronics Virtual COM Port, VID:PID 0483:5740, device serial 344634423132, location 1-5. COM7 and COM8 are unrelated Bluetooth serial links.

Read-only pyserial probes at 250000 baud opened COM9 successfully, sent M115 and M105 with LF termination, and received zero bytes. Both DTR low and high were tested, RTS low. Each probe closed the port. No motion, heater, solenoid, reset, bootloader or flash commands were sent.

Existing source configuration: SERIAL_PORT=2 routes Marlin G-code to hardware UART2 (board flags PA2/PA3). SERIAL_PORT_2=-1 was commented out, so no native USB G-code interface was selected. Windows enumeration can still occur without USB being a Marlin command input. This is a confirmed source configuration defect consistent with the observed symptom; the exact running firmware version could not be queried because it did not respond.

Correction: enable SERIAL_PORT_2=-1, retaining UART2 and BAUDRATE=250000. No solenoid, motor, bed, MCU or upload-offset changes. Effective compiler macros confirm NUM_SERIAL=2, HAS_MULTI_SERIAL=1, SERIAL_PORT=2 and SERIAL_PORT_2=-1. STM32 HAL.h maps the second interface to MSerialUSB.

Native USB CDC baud selection is virtual; 250000 is the configured host setting. Use 8N1, no flow control, DTR/connection enabled and LF/CRLF commands. After installing the corrected image, reconnect, recheck the COM number and send M115; expect FIRMWARE_NAME and ok. Send M105 to query temperature reporting.

This task has not flashed the board. Successful compilation does not establish successful COM9 communication on the corrected firmware. Post-flash M115/M105 validation remains required.
