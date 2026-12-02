# Application Architecture

Baseline recorded 2026-12-02. Keep this architecture fixed unless the user approves a change.

This is existing Marlin firmware, not a new application.
- Marlin/Configuration.h and Configuration_adv.h select features and temperature control.
- Marlin/src/pins/stm32h7/pins_SMARTPRINTCOREH7X.h maps board signals to MCU pins.
- Marlin/src/module/temperature.cpp reads temperatures and drives enabled heaters.
- PlatformIO environment STM32H743Vx_spc in ini/stm32h7.ini builds the board firmware.
- docs/project contains project instructions. records/heater-build contains durable inspection/build iterations.

The existing environment uses marlin_STM32H723ZE despite its H743 environment name. This task preserves that existing target definition.
