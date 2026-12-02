#!/bin/bash
repo=/home/yatin/ardupilot-1
git -C "$repo" show -s --format='%H%n%ad%n%s' HEAD
find "$repo/libraries/AP_HAL_ChibiOS/hwdef" -maxdepth 1 -iname '*smart*' -print
python3 - "$repo" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
for f in (p/'libraries/AP_HAL_ChibiOS/hwdef').glob('*/hwdef-bl.dat'):
 s=f.read_text(errors='replace')
 if 'MCU STM32H7xx STM32H723xx' in s: print(str(f), '\n',s[:3000])
PY
