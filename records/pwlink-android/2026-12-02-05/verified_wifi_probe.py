import subprocess,time,serial,re,xml.etree.ElementTree as E
from pathlib import Path
adb=['adb','-s','RZCYA02JX5M'];p=Path('records/pwlink-android/2026-12-02-05')
def run(*args):return subprocess.check_output(adb+list(args),stderr=subprocess.STDOUT).decode(errors='replace')
run('shell','cmd','wifi','connect-network','CUAVWLink_41224a','wpa2','cuavwlink')
status=''
for _ in range(20):
 status=run('shell','cmd','wifi','status')
 if 'Wifi is connected to "CUAVWLink_41224a"' in status:break
 time.sleep(.5)
p.joinpath('wifi-before-probe.txt').write_text(status)
assert 'Wifi is connected to "CUAVWLink_41224a"' in status,'Hotspot not connected'
run('shell','am','start','-n','com.triterria.solenoid/.MainActivity')
run('shell','uiautomator','dump','/sdcard/pwlink-tx2.xml');r=E.fromstring(run('shell','cat','/sdcard/pwlink-tx2.xml'))
n=next(n for n in r.iter('node') if n.get('text')=='Connect PW-Link');b=list(map(int,re.findall(r'\d+',n.get('bounds'))))
s=serial.Serial(port=None,baudrate=250000,timeout=.1);s.dtr=True;s.rts=False;s.port='COM9';s.open()
run('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2))
data=bytearray();end=time.monotonic()+10;nextsend=time.monotonic()+1
while time.monotonic()<end:
 if time.monotonic()>nextsend:s.write(b'M118 P1 PWLINK_TX_PROBE\n');nextsend=time.monotonic()+1
 data.extend(s.read(max(1,s.in_waiting)))
s.close();p.joinpath('usb-verified-wifi-probe.txt').write_text(data.decode(errors='replace'))
p.joinpath('wifi-after-probe.txt').write_text(run('shell','cmd','wifi','status'))
log=run('logcat','-d','-s','System.out:I');lines=[x for x in log.splitlines() if 'PWLINK' in x][-30:];p.joinpath('phone-verified-wifi-log.txt').write_text('\n'.join(lines));print('\n'.join(lines));print('USB:',data.decode(errors='replace'))
