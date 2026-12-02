# Heater output inspection - 2026-12-02

Status: source inspection completed; no physical waveform measurement performed. No firmware settings changed.

## Active Marlin channels

| Channel | MCU pin | Existing behavior |
| --- | --- | --- |
| Hotend 0 (first hotend) | PB11 | PID temperature control with software PWM; NOT on/off-only. |
| Hotend 1 | Not assigned | Disabled: EXTRUDERS=1, TEMP_SENSOR_1=0 and HEATER_1_PIN commented out. |
| Hotend 2 | Not assigned | Disabled: TEMP_SENSOR_2=0 and HEATER_2_PIN commented out. |
| Hotend 3 (if zero-based numbering was intended) | Not assigned | Disabled: TEMP_SENSOR_3=0; no active HEATER_3_PIN. |
| Bed | PB0 (comment identifies FAN4 output) | Full-power temperature bang-bang: 0 or 127 internal duty, from MAX_BED_POWER=255. Checks every 5000 ms. |
| Chamber | PA10 | Enabled, full-power temperature bang-bang: MAX_CHAMBER_POWER=255; PIDTEMPCHAMBER disabled. Checks every 5000 ms. |

Both bed and chamber still use Marlin's shared software PWM output scheduler. At duty 0/127 it holds off/on rather than using intermediate duty modulation. These are thermostatic outputs, not general-purpose manually latched outputs. Temperature limits and protection may turn them off.

## Physical heater connector interpretation

The source contains commented historical mappings: first heater PA10, second heater PE1, third heater PB11, bed PB2. If those match the board's physical labels, their CURRENT roles are:
- Heater 1 / PA10: chamber heater, full-power bang-bang.
- Heater 2 / PE1: FAN3, repurposed as chamber fan (CHAMBER_FAN_INDEX=3, static FAN_BASE=100/255); software PWM is enabled. NOT on/off-only.
- Heater 3 / PB11: hotend 0, PID/software PWM. NOT on/off-only.
- Original bed / PB2: no active bed assignment in this board header; bed control is redirected to PB0.

The historical mapping is an inference from comments, not schematic or hardware verification. Thus it is incorrect to certify all physical heater outputs as on/off-only.

## Source evidence

- Marlin/Configuration.h: EXTRUDERS=1; sensors at lines 569-579; PIDTEMP at 691; MAX_BED_POWER at 780; PIDTEMPBED disabled at 794; PIDTEMPCHAMBER disabled at 867; MAX_CHAMBER_POWER=255 at 876; FAN_SOFT_PWM at 3547; SOFT_PWM_SCALE=0 at 3554.
- Marlin/Configuration_adv.h: BED_CHECK_INTERVAL=5000; CHAMBER_CHECK_INTERVAL=5000; CHAMBER_FAN_INDEX=3; CHAMBER_FAN_BASE=100.
- Marlin/src/pins/stm32h7/pins_SMARTPRINTCOREH7X.h: active pins, commented historical heater pins and startup off writes.
- Marlin/src/module/temperature.cpp: hotend PID output at 1722 onward and duty assignment at 1889; bed bang-bang at 2033; chamber bang-bang at 2162; software PWM scheduler at 4016-4100.
- Marlin/src/inc/Conditionals-5-post.h: WRITE_HEATER macros write GPIO levels; PWM timing is supplied by temperature.cpp.

## Build target

MOTHERBOARD is BOARD_SMARTPRINTCOREH7X. Environment STM32H743Vx_spc is selected by platformio.ini and the pins registry. Despite its name, ini/stm32h7.ini selects marlin_STM32H723ZE (STM32H723ZET6, 550 MHz, 512 KiB flash), with flash offset 0. Existing target definition is preserved.
