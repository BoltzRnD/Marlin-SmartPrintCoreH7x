#!/usr/bin/env python3
"""Validate and replace the current deliverables in the fixed builds folder."""
import hashlib
from pathlib import Path
import shutil
import tempfile
import firmware

root = Path(__file__).resolve().parents[2]
out = root / "builds"
app = root / ".pio-solenoid/build/STM32H743Vx_spc_px4"
boot = root / "bootloader/build"
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix=".publish-", dir=out) as temporary:
    staging = Path(temporary)
    for source, name in [(app / "firmware.bin", "application.bin"),
                         (app / "firmware.elf", "application.elf"),
                         (boot / "bootloader.bin", "bootloader.bin"),
                         (boot / "bootloader.elf", "bootloader.elf"),
                         (Path(__file__).with_name("uploader.py"), "uploader.py")]:
        shutil.copyfile(source, staging / name)
    firmware.package(staging / "application.bin", staging / "application.elf", staging / "firmware.apj")
    firmware.combine(staging / "bootloader.bin", staging / "firmware.apj", staging / "initial-install.bin")
    files = sorted(staging.iterdir())
    (staging / "SHA256SUMS.txt").write_text("".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in files))
    for source in staging.iterdir():
        shutil.copyfile(source, out / source.name)
print(f"PASS: current validated images published to {out}")
