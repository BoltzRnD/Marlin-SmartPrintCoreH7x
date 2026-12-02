"""Capture read-only USB startup traffic and reconnect after a user-operated reset."""
from pathlib import Path
from datetime import datetime, timezone
import json
import time
import serial
from serial.tools import list_ports
archive = Path(__file__).resolve().parent
log = archive / 'startup-capture.jsonl'
end = time.monotonic() + 55
connection = None
next_query = 0
sequence = 0

def record(kind, **data):
    entry = {'utc': datetime.now(timezone.utc).isoformat(), 'kind': kind, **data}
    with log.open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(entry) + '\n')
    print(json.dumps(entry), flush=True)

record('begin', duration_seconds=55, commands=['M115 LF', 'M115 CRLF', 'M105 LF'])
try:
    while time.monotonic() < end:
        if connection is None:
            ports = [p for p in list_ports.comports() if p.vid == 0x0483 and p.pid == 0x5740]
            if not ports:
                time.sleep(.25)
                continue
            try:
                connection = serial.Serial(port=None, baudrate=250000, timeout=.1, write_timeout=1)
                connection.dtr = True
                connection.rts = False
                connection.port = ports[0].device
                connection.open()
                record('opened', port=connection.port)
                next_query = time.monotonic() + .5
            except Exception as error:
                record('open_error', error=repr(error))
                connection = None
                time.sleep(.5)
                continue
        try:
            data = connection.read(max(1, connection.in_waiting))
            if data:
                record('rx', hex=data.hex(), text=data.decode('utf-8', errors='replace'))
            if time.monotonic() >= next_query:
                command = [b'M115\n', b'M115\r\n', b'M105\n'][sequence % 3]
                written = connection.write(command)
                record('tx', command=command.decode('ascii'), bytes_written=written)
                sequence += 1
                next_query = time.monotonic() + 3
        except Exception as error:
            record('io_error', error=repr(error))
            connection.close()
            connection = None
            time.sleep(.25)
finally:
    if connection is not None:
        connection.close()
    record('end', port_closed=True)
