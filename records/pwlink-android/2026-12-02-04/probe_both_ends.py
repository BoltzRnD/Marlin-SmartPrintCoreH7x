import subprocess,serial,time,threading,xml.etree.ElementTree as E,re
from pathlib import Path
adb=['adb','-s','RZCYA02JX5M'];folder=Path('records/pwlink-android/2026-12-02-04')
def tree():
 subprocess.run(adb+['shell','uiautomator','dump','/sdcard/pwlink-auto.xml'],capture_output=True)
 return E.fromstring(subprocess.check_output(adb+['shell','cat','/sdcard/pwlink-auto.xml']))
def tap(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds'))));subprocess.run(adb+['shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)],capture_output=True)
s=serial.Serial(port=None,baudrate=250000,timeout=.1);s.dtr=True;s.rts=False;s.port='COM9';s.open();data=bytearray();stop=False
def read():
 while not stop:data.extend(s.read(max(1,s.in_waiting)))
t=threading.Thread(target=read);t.start()
try:
 r=tree();tap(next(n for n in r.iter('node') if n.get('text')=='Connect PW-Link'))
 end=time.monotonic()+35;selected=False
 while time.monotonic()<end:
  r=tree()
  for n in r.iter('node'):
   if n.get('text')=='CUAVWLink_41224a':tap(n);selected=True;print('Selected hotspot',flush=True);break
  if selected:break
  time.sleep(.5)
 time.sleep(10)
 r=tree();folder.joinpath('phone-automated-probe.xml').write_bytes(E.tostring(r))
 print([n.get('text') for n in r.iter('node') if n.get('text')],flush=True)
finally:
 stop=True;t.join();s.close();folder.joinpath('usb-automated-probe.txt').write_text(data.decode(errors='replace'));print('USB:',data.decode(errors='replace'),flush=True)
