#!/bin/bash
set -euo pipefail
workspace="$(pwd)"
revision=ed68f4e6aa8e8657f524dfa33469372694758793
cache="$HOME/.cache/smartprintcoreh7x-bootloader/ardupilot-$revision"
export PATH="/opt/gcc-arm-none-eabi-10-2020-q4-major/bin:$PATH"
mkdir -p "$(dirname "$cache")"
if ! test -d "$cache/.git"; then
 git init "$cache"
 git -C "$cache" remote add origin https://github.com/ArduPilot/ardupilot.git
 git -C "$cache" config remote.origin.promisor true
 git -C "$cache" config remote.origin.partialclonefilter blob:none
 # Reuse verified immutable objects without repacking the partial checkout.
 printf '%s\n' "$workspace/bootloader/vendor/ardupilot/.git/objects" > "$cache/.git/objects/info/alternates"
 cp "$workspace/bootloader/vendor/ardupilot/.git/shallow" "$cache/.git/shallow"
 git -C "$cache" update-ref refs/heads/pinned-source "$revision"
 git -C "$cache" sparse-checkout init --cone
 git -C "$cache" sparse-checkout set Tools/AP_Bootloader Tools/ardupilotwaf Tools/scripts libraries modules
 git -C "$cache" checkout --detach "$revision"
fi
test "$(git -C "$cache" rev-parse HEAD)" = "$revision"
git -C "$cache" submodule update --init --depth 1 modules/waf modules/ChibiOS modules/DroneCAN/libcanard modules/lwip modules/picolibc
mkdir -p "$cache/libraries/AP_HAL_ChibiOS/hwdef/SmartPrintCoreH7x"
cp "$workspace/bootloader/hwdef/SmartPrintCoreH7x/"*.dat "$cache/libraries/AP_HAL_ChibiOS/hwdef/SmartPrintCoreH7x/"
printf '%s\n' "$cache" > "$workspace/bootloader/build-source-path.txt"
git -C "$cache" submodule status
arm-none-eabi-gcc --version | head -1
