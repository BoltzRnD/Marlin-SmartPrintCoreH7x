from pathlib import Path
import importlib.util,json,re,struct
root=Path(__file__).resolve().parents[3]
p=Path(__file__).parent
spec=importlib.util.spec_from_file_location('package_tool',root/'bootloader/scripts/firmware.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
image,desc=m.verify(p/'artifacts/firmware.apj')
boot=(p/'artifacts/bootloader.bin').read_bytes()
stack,reset=m.vectors(boot,m.BASE,m.START)
elf=(p/'artifacts/bootloader.elf').read_bytes()
assert struct.unpack_from('<I',elf,24)[0]==reset
assert (p/'artifacts/initial-install.bin').read_bytes()==boot+b'\xff'*(131072-len(boot))+image
hw=(p/'generated-hwdef.h').read_text()
for port,pin in [('A',10),('E',1),('B',11)]:
 for register,mode in [('ODR','LOW'),('MODER','OUTPUT'),('OTYPER','PUSHPULL')]:
  block=re.search(r'#define VAL_GPIO'+port+'_'+register+r'\s+(.*?)(?=\n\n)',hw,re.S).group(1)
  prefix={'ODR':'ODR','MODER':'MODE','OTYPER':'OTYPE'}[register]
  assert f'PIN_{prefix}_{mode}({pin}U)' in block,(port,pin,register)
block=re.search(r'#define VAL_GPIOC_PUPDR\s+(.*?)(?=\n\n)',hw,re.S).group(1)
assert 'PIN_PUPDR_FLOATING(0U)' in block
assert '#define APJ_BOARD_ID 60000' in hw
for name,change in [('wrong-board',{'board_id':1}),('bad-hash',{'image_sha256':'0'*64})]:
 bad=dict(desc);bad.update(change);f=p/'artifacts'/f'{name}.apj';f.write_text(json.dumps(bad))
 try:m.verify(f)
 except ValueError:pass
 else:raise AssertionError(name+' was accepted')
old=(root/'records/pwm-input/2026-12-02-03/artifacts/firmware.bin').read_bytes()
try:m.package(root/'records/pwm-input/2026-12-02-03/artifacts/firmware.bin',root/'records/pwm-input/2026-12-02-03/artifacts/firmware.elf',p/'artifacts/rejected-standalone.apj')
except ValueError:pass
else:raise AssertionError('standalone image accepted as offset application')
print('PASS: package/hash/CRC, bootloader vectors and ELF entry, combined layout, generated solenoid GPIO modes/levels, PC0 no pulls, wrong-board/corrupt-package/standalone-image rejection')
print('Physical boot, USB enumeration and actual uploader transfer: NOT TESTED')
