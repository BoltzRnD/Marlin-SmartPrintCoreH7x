from pathlib import Path
import json
import re
archive = Path(__file__).resolve().parent
macros = {}
for line in (archive/'effective-macros.txt').read_text(encoding='utf-8-sig').splitlines():
    match = re.match(r'#define (\w+)\s*(.*)', line)
    if match:
        macros[match[1]] = match[2].strip()
assert macros['SERIAL_PORT'] == '2'
assert macros['SERIAL_PORT_2'] == '-1'
assert macros['NUM_SERIAL'] == '2'
assert macros['HAS_MULTI_SERIAL'] == '1'
assert macros['BAUDRATE'] == '250000'
assert 'MANUAL_SOLENOID_CONTROL' in macros
for index, pin in enumerate(('PA10','PE1','PB11')):
    assert macros[f'SOL{index}_PIN'] == pin
    assert f'HAS_SOLENOID_{index}' in macros
for name in ('HAS_HOTEND','HAS_HEATED_CHAMBER','HAS_FAN3','PIDTEMP'):
    assert name not in macros
for filename in ('com9-probe.json','com9-probe-dtr-on.json'):
    report = json.loads((archive/filename).read_text())
    assert report['opened'] is True
    assert [event['command'] for event in report['events'] if 'command' in event] == ['M115','M105']
    assert all(event['rx']['hex'] == '' for event in report['events'])
print('PASS: UART2 preserved; native USB enabled; two G-code serial interfaces selected')
print('PASS: digital solenoid settings preserved')
print('CONFIRMED: pre-flash COM9 probes opened successfully but received no bytes')
print('Post-flash USB communication: NOT TESTED; firmware not uploaded')
