from pathlib import Path
p=Path('/home/yatin/ardupilot-1')
print([f.name for f in (p/'Tools/AP_Bootloader').iterdir() if f.is_file()])
for name in ['Tools/AP_Bootloader/bl_protocol.cpp','Tools/AP_Bootloader/bl_protocol.h','Tools/AP_Bootloader/support.cpp','Tools/AP_Bootloader/main.cpp','Tools/AP_Bootloader/app_comms.cpp']:
 f=p/name
 if f.exists():
  lines=f.read_text().splitlines()
  for i,line in enumerate(lines):
   if any(x in line for x in ['jump_to_app','TIMEOUT','BOOTLOADER_DELAY','BOOTLOADER_TIMEOUT','CHECK_FIRMWARE','USB_VENDOR','USB_PRODUCT','APP_START_ADDRESS']):
    print(name,i+1,'\n'.join(lines[max(0,i-2):i+8]))
