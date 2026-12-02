#!/bin/bash
for repo in /home/yatin/ardupilot-1 /home/yatin/drone_visual_follower/ardupilot; do
 echo "$repo"
 git -C "$repo" rev-parse HEAD
 git -C "$repo" remote get-url origin
 git -C "$repo" submodule status modules/ChibiOS modules/waf modules/DroneCAN/libcanard
 if test -f "$repo/libraries/AP_HAL_ChibiOS/hwdef/scripts/STM32H723xx.py"; then echo H723_PRESENT; fi
done
