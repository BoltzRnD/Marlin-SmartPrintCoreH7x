# User Manual

Read the inspection report in records/heater-build before using heater outputs. Board labels and Marlin heater numbers may differ. This task checks source and builds firmware; it does not verify physical output waveforms.

## Interpretation for this build

The first enabled Marlin hotend is PB11 and uses PID/software PWM. PA10 is the chamber heater with full-power bang-bang control. PE1 is a chamber fan with PWM. Bed control uses PB0 with full-power bang-bang control. PB2 is no longer assigned as the bed output. Physical connector numbering must be checked against board wiring; the inspection report explains the historical mapping in the source comments.
