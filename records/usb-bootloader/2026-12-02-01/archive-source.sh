#!/bin/bash
set -euo pipefail
workspace="$(pwd)"
cache="$(cat bootloader/build-source-path.txt)"
cd "$cache"
git diff > "$workspace/records/usb-bootloader/2026-12-02-01/upstream-changes.patch"
git submodule status > "$workspace/records/usb-bootloader/2026-12-02-01/submodule-revisions.txt"
tar --exclude=.git --exclude=build --exclude=.waf* --exclude=__pycache__ -czf "$workspace/records/usb-bootloader/2026-12-02-01/artifacts/bootloader-source.tar.gz" .
