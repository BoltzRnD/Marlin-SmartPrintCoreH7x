"""Read-only PW-Link UDP CLI check. Join the hotspot before running this script."""
import argparse
import socket
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--host', default='192.168.4.1')
parser.add_argument('--port', type=int, default=0, help='Bridge UDP input port; 0 probes 14550 and 14555')
parser.add_argument('--listen-port', type=int, default=14550)
parser.add_argument('--timeout', type=float, default=8)
args = parser.parse_args()
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
    udp.bind(('', args.listen_port))
    udp.settimeout(.3)
    end = time.monotonic() + args.timeout
    next_probe = 0
    response = ''
    while time.monotonic() < end:
        if time.monotonic() >= next_probe:
            for port in ([args.port] if args.port else [14550, 14555]):
                udp.sendto(b'M115\n', (args.host, port))
                print(f'TX {args.host}:{port} M115')
            next_probe = time.monotonic() + 1.5
        try:
            data, peer = udp.recvfrom(8192)
            if peer[0] != args.host:
                continue
            text = data.decode('utf-8', errors='replace')
            print(f'RX {peer}: {text}', end='' if text.endswith('\n') else '\n')
            response += text
            if 'FIRMWARE_NAME:Marlin' in response and '\nok' in response:
                print(f'PASS: Marlin G-code is reachable; bridge peer {peer[0]}:{peer[1]}')
                raise SystemExit(0)
        except socket.timeout:
            pass
    print('NOT VERIFIED: no complete M115 reply; no actuator commands were sent.')
    raise SystemExit(1)
