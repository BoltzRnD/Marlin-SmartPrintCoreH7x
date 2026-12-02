# USB runtime verification result

2026-12-02 (Asia/Calcutta). PASS: actual COM9 G-code communication is restored.

User confirmed flashing and restarting the iteration 03 USB-enabled BIN. Read-only live capture received:
- 12 M115 firmware-information responses with ok.
- 6 M105 temperature responses with ok.
- Firmware identity: Marlin 2.1.3-beta2, compiled Dec 2 2026 13:18:41; matches the USB-corrected build.
- LF and CRLF termination both worked.
- COM9, 250000 baud, 8 data bits, no parity, one stop bit, no flow control, DTR on, RTS off.
- No port-open or I/O errors; capture completed and released COM9.
- No actuator commands and no reset/flash commands were sent by this test.

Examples from the live board:
```text
FIRMWARE_NAME:Marlin 2.1.3-beta2 (Dec  2 2026 13:18:41)
ok
ok B:-15.00 /0.00 S:47.85 @:0 B@:0
```

USB CDC ignores baud selection in the framework; 250000 is the tested terminal setting. Set LF or CRLF line endings and enable DTR/connection if available. Only one application can own COM9; the diagnostic has closed it. Subsequent COM numbers can change after reconnecting.

Prior silent captures are retained. The exact cause of the user's earlier post-flash silence was not proven. Current communication success is observed, not inferred from the build. Physical solenoid output behavior is not part of this read-only communication test.

Separate source finding for review: the custom H723ZE USB pin map contains PA10 as USB ID. This can conflict with SOL0 startup mode; it was not changed or electrically tested here. See journal and inputs/PeripheralPins.c. Avoid treating this result as an electrical validation of the solenoid outputs.
