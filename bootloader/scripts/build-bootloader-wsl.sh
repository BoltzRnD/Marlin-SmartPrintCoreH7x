#!/bin/bash
set -euo pipefail
workspace="$(pwd)"
cache="$(cat bootloader/build-source-path.txt)"
export PATH="/opt/gcc-arm-none-eabi-10-2020-q4-major/bin:$PATH"
source /home/yatin/venv-ardupilot/bin/activate
cp "$workspace/bootloader/hwdef/SmartPrintCoreH7x/"*.dat "$cache/libraries/AP_HAL_ChibiOS/hwdef/SmartPrintCoreH7x/"
cd "$cache"
python3 - <<'PYFIX'
from pathlib import Path
p = Path('Tools/ardupilotwaf/ardupilotwaf.py')
s = p.read_text()
old = "    possible_groups.remove('bin')       # Remove `bin` so as not to duplicate all items in bin"
new = "    if 'bin' in possible_groups:\n        possible_groups.remove('bin')"
if old in s:
    p.write_text(s.replace(old, new))
elif new not in s:
    raise SystemExit('Unexpected upstream group selection code')
p = Path('libraries/AP_HAL_ChibiOS/hwdef/common/stm32h7_type2_mcuconf.h')
s = p.read_text()
if '#elif STM32_HSECLK == 25000000U' not in s:
    marker = '#else\n#error "Unsupported HSE clock"'
    branch = '#elif STM32_HSECLK == 25000000U\n#define STM32_HSE_ENABLED TRUE\n#define STM32_HSI_ENABLED FALSE\n#define STM32_PLL1_DIVM_VALUE 5\n#define STM32_PLL2_DIVM_VALUE 5\n#define STM32_PLL3_DIVM_VALUE 25\n#define STM32_PLLSRC STM32_PLLSRC_HSE_CK\n#define STM32_CKPERSEL STM32_CKPERSEL_HSE_CK\n'
    assert marker in s
    s = s.replace(marker, branch + marker)
    s = s.replace('(STM32_HSECLK == 16000000U)\n', '(STM32_HSECLK == 16000000U) || (STM32_HSECLK == 25000000U)\n')
    marker = '#endif // clock selection'
    override = "#if STM32_HSECLK == 25000000U\n// Preserve 400/800/384MHz PLL VCOs with the board's 25MHz HSE.\n#undef STM32_PLL1_DIVN_VALUE\n#undef STM32_PLL2_DIVN_VALUE\n#undef STM32_PLL3_DIVN_VALUE\n#define STM32_PLL1_DIVN_VALUE 80\n#define STM32_PLL2_DIVN_VALUE 160\n#define STM32_PLL3_DIVN_VALUE 384\n#endif\n"
    s = s.replace(marker, override + marker)
    p.write_text(s)
PYFIX
python3 "$workspace/bootloader/scripts/patch-marlin-handoff.py"
python3 ./waf configure --board SmartPrintCoreH7x --bootloader --no-submodule-update
python3 ./waf bootloader -j 4
mkdir -p "$workspace/bootloader/build"
cp build/SmartPrintCoreH7x/bin/AP_Bootloader.bin "$workspace/bootloader/build/bootloader.bin"
cp build/SmartPrintCoreH7x/bootloader/AP_Bootloader "$workspace/bootloader/build/bootloader.elf"
cp build/SmartPrintCoreH7x/hwdef.h "$workspace/bootloader/build/hwdef.h"
git rev-parse HEAD > "$workspace/bootloader/build/upstream-revision.txt"
git submodule status > "$workspace/bootloader/build/submodule-revisions.txt"
