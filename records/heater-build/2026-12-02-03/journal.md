# Iteration journal

2026-12-02 (Asia/Calcutta)
- User reports no USB G-code communication on COM9.
- Enumeration: COM9 STMicroelectronics Virtual COM Port, USB 0483:5740, serial 344634423132, location 1-5. COM7/COM8 are Bluetooth ports.
- Source configuration routes G-code to SERIAL_PORT=2 (hardware UART2 PA2/PA3); SERIAL_PORT_2=-1 (native USB) is commented out. BAUDRATE=250000.
- Plan: read-only M115/M105 probe; preserve existing UART2 and enable USB as the second G-code serial interface if necessary. No actuator commands, resets or flashing are authorized by this diagnostic step.
- COM9 opened successfully but returned no bytes for M115/M105 with DTR off. Repeated read-only probe with DTR on to check terminal line state. Enabled SERIAL_PORT_2=-1 in source; original SERIAL_PORT=2 and solenoid settings are retained. No firmware uploaded.
- Build attempt 01 succeeded in 241.41 seconds, flash 241316 bytes, RAM 34752 bytes. Native USB/multi-serial and solenoid symbols inspected. BIN and ELF archived. Existing developer-mode warnings retained. No programmer detected in connected-device listing, no upload attempted. Post-flash communication verification remains pending.
