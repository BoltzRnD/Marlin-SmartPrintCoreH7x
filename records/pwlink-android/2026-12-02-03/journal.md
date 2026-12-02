# Baud/connection diagnosis

2026-12-02 (Asia/Calcutta)
- User reported app no-reply message and confirmed flashing/restarting.
- Read source and archived inputs: UART2 BAUDRATE=57600, USB BAUDRATE_2=250000, UART2 PA2/PA3 selected.
- Phone app is joined to CUAVWLink_41224a, 192.168.4.2. UI says no Marlin reply.
- User connected controller USB. Read-only M115/M503 on COM9 returned successfully.
- Live firmware reports Dec 2 2026 13:18:41. Exact banner matches old heater-build iteration 03 BIN (UART2 250000).
- New PW-Link BIN contains banner Dec 2 2026 15:08:50. Therefore the intended new image is not currently executing, regardless of the user's attempted flash.
- Created an identical uniquely named copy in iteration 01 artifacts: SmartPrintCoreH7x-PWLink-57600-150850.bin. SHA256 must match original BCA1964DC0D6D079405CE7DF252E2648DACF3F799FF9011FDA94E26BB7E1CA13.
- No firmware uploaded or actuator commands sent. Need flash/boot the named image and verify M115 shows 15:08:50 before retesting Wi-Fi. Existing environment upload flash base is 0x08000000; actual flashing procedure must target that configured image/address.
