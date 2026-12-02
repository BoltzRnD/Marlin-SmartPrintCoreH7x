#include "../../Marlin/src/feature/mavlink_bootloader_request.h"
#include <assert.h>
#include <stdio.h>
int main(){
{unsigned char frame[]={253,31,0,0,0,255,0,76,0,0,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,0,1,212,15}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits==1);}
{unsigned char frame[]={253,29,0,0,0,255,0,76,0,0,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,37,168}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits==1);}
{unsigned char frame[]={253,31,0,0,0,255,0,76,0,0,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,0,2,188,37}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits==0);}
{unsigned char frame[]={253,31,0,0,0,255,0,76,0,0,0,0,128,63,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,246,0,1,233,6}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits==0);}
{unsigned char frame[]={253,31,0,0,0,255,0,76,0,0,0,0,64,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,245,0,1,25,42}; MavlinkBootloaderRequest p; unsigned hits=0; for(unsigned i=0;i<sizeof(frame);++i){assert(p.consume(frame[i],i)); hits+=p.reboot;} assert(hits==0);}
puts("PASS: pymavlink MAVLink2 normal/broadcast bootloader commands, other target/command/normal reboot rejection");}
