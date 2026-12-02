"""Read-only COM9 diagnostic. Does not send motion, heater or solenoid commands."""
from pathlib import Path
from datetime import datetime, timezone
import json
import sys
import time
import serial
from serial.tools import list_ports

archive = Path(__file__).resolve().parent
dtr = '--dtr' in sys.argv
report = {'utc': datetime.now(timezone.utc).isoformat(), 'port': 'COM9',
          'baudrate': 250000, 'dtr': dtr, 'rts': False,
          'ports': [{'port': p.device, 'description': p.description, 'hwid': p.hwid}
                    for p in list_ports.comports()], 'events': []}

def capture(connection, seconds):
    data = bytearray()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        data.extend(connection.read(max(1, connection.in_waiting)))
    return {'hex': data.hex(), 'text': data.decode('utf-8', errors='replace')}

connection = serial.Serial(port=None, baudrate=250000, timeout=0.2, write_timeout=2)
connection.dtr = dtr
connection.rts = False
connection.port = 'COM9'
try:
    connection.open()
    report['opened'] = True
    report['events'].append({'phase': 'initial', 'rx': capture(connection, 1)})
    for command in ('M115', 'M105'):
        connection.write((command + '\n').encode('ascii'))
        connection.flush()
        report['events'].append({'command': command, 'rx': capture(connection, 2)})
except Exception as exc:
    report['error'] = repr(exc)
finally:
    if connection.is_open:
        connection.close()
    filename = 'com9-probe-dtr-on.json' if dtr else 'com9-probe.json'
    (archive / filename).write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
