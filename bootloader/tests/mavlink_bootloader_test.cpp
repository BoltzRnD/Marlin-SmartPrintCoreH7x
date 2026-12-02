#include "../../Marlin/src/feature/mavlink_bootloader_request.h"
#include <assert.h>
#include <stdio.h>
int main() {
unsigned char frame0[]={254,33,114,255,0,76,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,0,1,0,0,83,107};
{ MavlinkBootloaderRequest p; unsigned hits=0;
 for (unsigned i=0;i<sizeof(frame0);++i) {assert(p.consume(frame0[i],i));hits+=p.reboot;}
 assert(hits==1);
 frame0[sizeof(frame0)-1]^=1;
 for (unsigned i=0;i<sizeof(frame0);++i) {p.consume(frame0[i],1000+i);assert(!p.reboot);}
 assert(!p.consume('M',2000));
 p.consume(0xfe,2100);p.consume(33,2101);assert(!p.consume('M',2300));
}
unsigned char frame1[]={254,33,69,255,0,76,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,0,0,0,0,204,55};
{ MavlinkBootloaderRequest p; unsigned hits=0;
 for (unsigned i=0;i<sizeof(frame1);++i) {assert(p.consume(frame1[i],i));hits+=p.reboot;}
 assert(hits==1);
 frame1[sizeof(frame1)-1]^=1;
 for (unsigned i=0;i<sizeof(frame1);++i) {p.consume(frame1[i],1000+i);assert(!p.reboot);}
 assert(!p.consume('M',2000));
 p.consume(0xfe,2100);p.consume(33,2101);assert(!p.consume('M',2300));
}
puts("PASS: both upstream uploader reboot packets; bad CRC rejection; ASCII pass-through; truncated frame timeout");}
