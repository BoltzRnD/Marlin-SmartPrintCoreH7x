"""Check effective compiler configuration for solenoid ownership conflicts.

Run from the repository root after generating effective-macros.txt.
This validates configuration and source paths, not electrical behavior.
"""
from pathlib import Path
import re

archive = Path(__file__).resolve().parent
root = archive.parents[2]
macros = {}
for line in (archive / 'effective-macros.txt').read_text(encoding='utf-8-sig').splitlines():
    match = re.match(r'#define (\w+)\s*(.*)', line)
    if match:
        macros[match[1]] = match[2].strip()

for index, pin in enumerate(('PA10', 'PE1', 'PB11')):
    assert macros[f'SOL{index}_PIN'] == pin
    assert f'HAS_SOLENOID_{index}' in macros
    owners = [name for name, value in macros.items()
              if name.endswith('_PIN') and value == pin]
    assert owners == [f'SOL{index}_PIN'], (pin, owners)
    print(f'PASS: {pin} is owned only by SOL{index}')

assert 'MANUAL_SOLENOID_CONTROL' in macros
assert 'EXT_SOLENOID' not in macros
assert macros['HOTENDS'] == '0'
assert macros['EXTRUDERS'] == '1'
for feature in ('HAS_HOTEND', 'HAS_HEATED_CHAMBER', 'HAS_FAN3', 'PIDTEMP',
                'CHAMBER_FAN', 'DIRECT_PIN_CONTROL'):
    assert feature not in macros, feature
assert macros['HEATER_BED_PIN'] == 'PB0'
assert 'HAS_HEATED_BED' in macros
print('PASS: former PWM/temperature owners disabled; E motor and bed retained')

board = (root / 'Marlin/src/pins/stm32h7/pins_SMARTPRINTCOREH7X.h').read_text()
for index in range(3):
    assert f'OUT_WRITE(SOL{index}_PIN, LOW)' in board
solenoid = (root / 'Marlin/src/feature/solenoid.cpp').read_text()
assert 'OUT_WRITE(SOL##N##_PIN, state)' in solenoid
assert not re.search(r'analogWrite|set_pwm|soft_pwm', solenoid)
handler = (root / 'Marlin/src/gcode/control/M380_M381.cpp').read_text()
assert "enable_solenoid(parser.intval('S', active_extruder))" in handler
assert "disable_solenoid(parser.intval('S', active_extruder))" in handler
print('PASS: startup LOW; native M380/M381 indexed path uses GPIO writes')
print('Hardware waveform, polarity, startup transient and command tests: NOT RUN')

