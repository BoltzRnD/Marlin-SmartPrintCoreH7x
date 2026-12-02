# Endstop PWM input feasibility - 2026-12-02
Status: source/datasheet study only; no physical waveform test and no firmware changes.

Requested scope: check endstop inputs for receiving ArduPilot servo PWM.

Board header maps X endstop to PC0, Y to PC1, Z to PC2. STM32H723ZE package is LQFP144; PC0/PC1 are ordinary GPIOs suitable for CHANGE interrupts and software pulse-width measurement. Neither has a timer capture alternate function in the board variant. Prefer X/PC0, with Y/PC1 an alternative. These are currently assigned as Marlin endstops, so firmware must explicitly relinquish endstop ownership before reusing them. ENDSTOP_INTERRUPTS_FEATURE is currently disabled; enabling it alone does not decode servo PWM.

Z/PC2 needs additional verification: H723ZE exposes PC2_C on the package, and variant tables use PC_2_C. Do not recommend it as the first input without verifying routing and analog-switch behavior. No board schematic was found in the repository; connector voltage, filtering, pullups, isolation and signal inversion are unverified. MCU capability does not guarantee board connector electrical compatibility.

ArduPilot standard servo output uses pulse widths typically 1000-2000 us; use ordinary servo PWM, not DShot, for this approach. GPIO edge timestamps can decode pulse width without PWM-output hardware. Custom firmware needs pulse validity checks, stale-signal handling and mapping to the existing digital solenoids. Existing Marlin endstop readings do not perform this function. Use common GND and verify connector signal voltage before wiring; do not connect servo power to the signal pin. Recommend 3.3 V signal pending board interface verification.

Sources:
- Marlin/src/pins/stm32h7/pins_SMARTPRINTCOREH7X.h lines78-80
- Marlin/src/HAL/STM32/endstop_interrupts.h
- Marlin/Configuration.h ENDSTOP_INTERRUPTS_FEATURE and ENDSTOPPULLUPS commented
- buildroot/share/PlatformIO/variants/MARLIN_H723ZE/PeripheralPins.c
- https://www.st.com/resource/en/datasheet/dm00701028.pdf (DS13313 Rev5, pin descriptions and alternate functions)
- https://ardupilot.org/copter/docs/common-servo.html (standard servo PWM output)

Remaining decision before implementation: one PWM input triggering the complete timed macro, or separate PWM channels directly commanding individual solenoids. No architecture change made.
