# Firmware build result

2026-12-02 (Asia/Calcutta). PASS: STM32H743Vx_spc built with UART2 57600 baud and native USB retained.

- Flash 241300 / 524288 bytes (46.0%). RAM 34752 / 577536 bytes (6.0%).
- Build duration 338.96 seconds; existing MARLIN_DEV_MODE warnings retained.
- PA10 USB-ID mapping removed so device USB startup does not take ownership of SOL0. PA11/PA12 remain USB data pins.
- SOL0 PA10, SOL1 PE1, SOL2 PB11 remain native digital manual solenoids.
- UART2 PA2 TX / PA3 RX remains the SBC_USART connection confirmed by the user. BAUDRATE=57600; BAUDRATE_2=250000 for USB.
- Durable BIN/ELF are in artifacts/. They are not flashed by this build.
- User confirmed stock CUAV PW-Link and the requested X/Y/Z sequence. Its hotspot was initially invisible, later user-powered on. Computer remains on its internet Wi-Fi; no network switching done.

Tool setup: Android CLI ZIP hash verified against the Android download page. Bootstrap attempt 01 failed on a OneDrive directory rename; attempt 02 copied instead and succeeded. SDK CLI package revision is 22.0 (temporary first extraction directory was labeled 19.0; corrected to 22.0). SDK platforms;android-35 and build-tools;35.0.0 installed locally. No Android device connected through adb at inspection.

Hardware Wi-Fi/UART forwarding and physical output tests: NOT RUN. Android app work follows in milestone M7.
