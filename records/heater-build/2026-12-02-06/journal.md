# Runtime USB investigation journal

2026-12-02 (Asia/Calcutta)
- User confirmed flashing and restarting the exact USB-corrected iteration 03 BIN. Previous assumption that installation was pending is superseded by this report; successful communication is still unverified.
- Existing input routing is confirmed compiled into USB+UART2 MultiSerial. USB CDC core ignores baud setting.
- New source observation: the H723ZE USB HS-in-FS PinMap configures PA10 as USB ID, although PA10 was repurposed as SOL0. USB initialization runs after BOARD_PREINIT and can override its GPIO mode. This is a confirmed configuration ownership conflict; its relationship to the communication failure is not yet established.
- Reviewing startup and capturing read-only serial traffic to distinguish transport failure from firmware startup/halt.
- Runtime result changed: the 55-second capture opened COM9 successfully and immediately received valid firmware replies. User confirmed installation; M115 reports Marlin 2.1.3-beta2 built 2026-12-02 13:18:41, matching iteration 03. No reset was requested or performed.
- Final capture result PASS: 12 M115 replies and 6 M105 replies; LF and CRLF commands worked, no I/O/open errors, port closed. Settings: 250000 baud, 8N1, no flow control, DTR true, RTS false. No motion/heater/solenoid commands sent. Exact cause of earlier post-flash silence was not established; current USB communication is directly verified.
- Source limitation recorded separately: custom USB PinMap includes PA10 as USB ID, potentially overriding SOL0 startup GPIO mode. No variant/source changes or actuator tests were made in this communication verification. No claim of full electrical solenoid validation is made.
