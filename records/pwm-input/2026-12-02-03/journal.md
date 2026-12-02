# PC0 5V tolerance check - 2026-12-02
Status: datasheet check PASS for MCU pin, conditional; connector circuitry unverified. Firmware correction/build PASS.

User requested verifying PC0 5V tolerance. MCU target STM32H723ZET6. ST DS13313 Rev5 (May2025), pin table7 printedpage59: PC0, LQFP144 pin26, FT_ha. Legend table6 printedpage56: FT denotes 5V-tolerant I/O. Digital I/O electrical characteristics printedpage127 footnote7 require disabling internal pull-up AND pull-down for voltages above the lowest relevant supply plus0.3V. Operating voltage limits are supply-dependent (table12 printedpage90); do not drive 5V into an unpowered MCU. This is not a 5V analog-input rating.

Previous PWM iteration02 enabled SET_INPUT_PULLDOWN; it must not be used as the recommended 5V configuration. Change to SET_INPUT (floating digital input) before attaching CHANGE interrupt. Framework interrupt setup preserves the existing pull selection; inspected WInterrupts.cpp and SrcWrapper interrupt.cpp. Recommended external weak pulldown (e.g.47k to GND) if the board lacks suitable input bias; confirm actual connector circuit first. No board schematic found, no voltage measurement or physical test performed.

Primary source: https://www.st.com/resource/en/datasheet/stm32h723ve.pdf (DS13313 Rev5). Original dm00701028 endpoint unavailable through browser; alternate official part-number PDF opened successfully. Source base99c94d4b8b. No sequence timing/state logic change.

Build completed SUCCESS/native exit0 in35.70s; flash240172 bytes, RAM34800 bytes. Same sequence logic and previously passed seven assertions; GPIO pull configuration changed only. No physical voltage/PWM testing. Official datasheet PDF retained in artifacts with download metadata. Initial source ZIP failed on pre1980 framework file timestamps; partial ZIP retained and replaced by a complete byte-preserving snapshot. BIN SHA256: 76d8d46889bab83f84d8579d597d49e2cf8465fec942ed72357a6de7827b9fde
