import subprocess,time,xml.etree.ElementTree as E,re
from pathlib import Path
adb=['adb','-s','RZCYA02JX5M'];p=Path('records/pwlink-android/2026-12-02-07')
def run(*a):return subprocess.check_output(adb+list(a),stderr=subprocess.STDOUT).decode(errors='replace')
for _ in range(20):
 status=run('shell','cmd','wifi','status')
 if 'Wifi is connected to "CUAVWLink_41224a"' in status:break
 time.sleep(.5)
p.joinpath('stock-query-wifi-before.txt').write_text(status)
assert 'Wifi is connected to "CUAVWLink_41224a"' in status,'Hotspot join failed'
run('shell','uiautomator','dump','/sdcard/pwlink-loop.xml');r=E.fromstring(run('shell','cat','/sdcard/pwlink-loop.xml'))
n=next(n for n in r.iter('node') if n.get('text')=='Connect PW-Link');b=list(map(int,re.findall(r'\d+',n.get('bounds'))));run('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2))
time.sleep(10)
lines=[x for x in run('logcat','-d','-s','System.out:I').splitlines() if 'PWLINK' in x][-40:];p.joinpath('stock-query-log.txt').write_text('\n'.join(lines));print('\n'.join(lines))
p.joinpath('stock-query-wifi-after.txt').write_text(run('shell','cmd','wifi','status'))

