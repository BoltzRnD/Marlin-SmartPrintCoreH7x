"""Run only after user approves temporary PC Wi-Fi switching; restore in finally."""
from pathlib import Path
import subprocess,socket,time,json,datetime
folder=Path(__file__).resolve().parent
profile='Codex-PWLink-loopback'
original='Airtel_gaur_7214'
xml=folder/'temporary-wifi-profile.xml'
xml.write_text('''<?xml version="1.0"?><WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1"><name>Codex-PWLink-loopback</name><SSIDConfig><SSID><name>CUAVWLink_41224a</name></SSID></SSIDConfig><connectionType>ESS</connectionType><connectionMode>manual</connectionMode><MSM><security><authEncryption><authentication>WPA2PSK</authentication><encryption>AES</encryption><useOneX>false</useOneX></authEncryption><sharedKey><keyType>passPhrase</keyType><protected>false</protected><keyMaterial>cuavwlink</keyMaterial></sharedKey></security></MSM></WLANProfile>''',encoding='utf-8')
events=[]
def run(*args):
 result=subprocess.run(args,capture_output=True,text=True)
 events.append({'command':list(args),'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
 return result.stdout
try:
 run('netsh','wlan','add','profile','filename='+str(xml),'user=current')
 run('netsh','wlan','connect','name='+profile,'interface=Wi-Fi')
 for _ in range(30):
  state=run('netsh','wlan','show','interfaces')
  if 'CUAVWLink_41224a' in state:
   time.sleep(2)
   break
  time.sleep(.5)
 else:raise RuntimeError('PW-Link association not established')
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
  udp.bind(('',14550));udp.settimeout(.25)
  deadline=time.monotonic()+10;nextsend=0
  while time.monotonic()<deadline:
   if time.monotonic()>nextsend:
    for port in (14550,14555):
     payload=b'PWLINK_PC_LOOPBACK_20261202\n'
     udp.sendto(payload,('192.168.4.1',port));events.append({'tx_port':port,'hex':payload.hex()})
    nextsend=time.monotonic()+1
   try:
    data,peer=udp.recvfrom(8192);events.append({'rx_peer':peer,'hex':data.hex(),'text':data.decode(errors='replace')})
   except socket.timeout:pass
except Exception as error:events.append({'error':repr(error)})
finally:
 run('netsh','wlan','connect','name='+original,'interface=Wi-Fi')
 for _ in range(30):
  if original in run('netsh','wlan','show','interfaces'):break
  time.sleep(.5)
 run('netsh','wlan','delete','profile','name='+profile,'interface=Wi-Fi')
 (folder/'pc-loopback-results.json').write_text(json.dumps(events,indent=2),encoding='utf-8')
 print(json.dumps(events,indent=2))
