# Application Architecture - PC0 PWM input extension

Approved scope on 2026-12-02: user selected PC0 and the full 2s/2s/2s sequence. The original Application-Architecture.md remains unchanged. Keep this extension fixed without consent.

ArduPilot standard servo PWM -> X-endstop signal PC0 -> STM32 CHANGE interrupt timestamps -> pure sequence state machine -> Marlin idle task -> existing digital solenoid functions -> S0/PA10 and S1/PE1.

PC0 has one owner: PWM input. X endstop assignment is disabled and G28 is rejected. S2/PB11 stays independent. Native USB G-code and UART2 remain. No Wi-Fi or Android change is required for this path. Interrupt capture does not actuate outputs; main-loop servicing performs all state changes. There is no additional protocol or external library. Configuration enables the feature; the board pin header reserves the input; normal PlatformIO builds the same MCU target.

User-requested parameter update2026-12-10: S0 and S1 activation durations are each10seconds; the intermediate OFF wait stays2seconds. Architecture unchanged.

User-requested ownership update2026-12-30: PC0 is reassigned from PWM input to X-min and the PWM feature is disabled. Homing is restored; historical PWM sequence architecture above is inactive in this configuration.
