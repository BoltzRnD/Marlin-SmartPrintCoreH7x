from pathlib import Path
from pymavlink.dialects.v20 import common as mav
m=mav.MAVLink(None,srcSystem=255,srcComponent=0)
fixtures=[]
for name,target,param,command,expected in [('v2-valid',1,3,246,True),('v2-broadcast',0,3,246,True),('v2-other-system',2,3,246,False),('v2-normal-reboot',1,1,246,False),('v2-other-command',1,3,245,False)]:
 b=m.command_long_encode(target,0,command,0,param,0,0,0,0,0,0).pack(m)
 fixtures.append((name,b,expected))
s='#include "../../Marlin/src/feature/mavlink_bootloader_request.h"\n#include <assert.h>\n#include <stdio.h>\nint main(){\n'
for name,b,expected in fixtures:
 s+='{unsigned char frame[]={'+','.join(str(x) for x in b)+'}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits=='+str(int(expected))+');}\n'
s+='puts("PASS: pymavlink MAVLink2 normal/broadcast bootloader commands, other target/command/normal reboot rejection");}\n'
Path('bootloader/tests/mavlink_v2_test.cpp').write_text(s)
