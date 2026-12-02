#!/bin/bash
find /home/yatin -maxdepth 2 -type d -iname '*ardupilot*' -print
ls /opt
find /opt -maxdepth 4 -name arm-none-eabi-gcc -print 2>/dev/null
command -v python3
command -v make
