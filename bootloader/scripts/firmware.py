#!/usr/bin/env python3
"""Package and validate Marlin images for the local PX4-compatible bootloader."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import zlib

BOARD = json.loads((Path(__file__).resolve().parents[1] / "board.json").read_text())
BASE = BOARD["flash_base"]
START = BASE + BOARD["application_offset"]
END = BASE + BOARD["flash_size"]
CAPACITY = END - START


def vectors(image, start, end):
    if len(image) < 8 or len(image) > end - start:
        raise ValueError("Image size is outside its flash partition")
    stack, reset = struct.unpack_from("<II", image)
    ram = ((0x20000000, 0x20020000), (0x24000000, 0x24050000),
           (0x30000000, 0x30008000), (0x38000000, 0x38004000))
    if stack % 8 or not any(low < stack <= high for low, high in ram):
        raise ValueError("Initial stack is outside the board SRAM regions")
    if not reset & 1 or not start <= (reset & ~1) < start + len(image):
        raise ValueError("Reset vector is not Thumb code inside this image/partition")
    return stack, reset


def check_elf(path, reset):
    data = Path(path).read_bytes()
    if data[:7] != b"\x7fELF\x01\x01\x01" or struct.unpack_from("<H", data, 18)[0] != 40:
        raise ValueError("Expected a little-endian ARM ELF32 file")
    entry, phoff = struct.unpack_from("<II", data, 24)
    phsize, phnum = struct.unpack_from("<HH", data, 42)
    if entry != reset or phsize < 32:
        raise ValueError("ELF entry point does not match the binary reset vector")
    flash_segments = []
    for index in range(phnum):
        kind, _, _, physical, size, _, _, _ = struct.unpack_from("<8I", data, phoff + index * phsize)
        if kind == 1 and size and BASE <= physical < END:
            if physical < START or physical + size > END:
                raise ValueError("ELF load segment overlaps bootloader or exceeds flash")
            flash_segments.append((physical, size))
    if not flash_segments or min(address for address, _ in flash_segments) != START:
        raise ValueError("ELF does not start at the bootloader application address")
    return flash_segments


def crc(image):
    # PX4's CRC has initial state zero and no final XOR.
    return zlib.crc32(image + b"\xff" * (CAPACITY - len(image)), 0xFFFFFFFF) ^ 0xFFFFFFFF


def verify(path):
    desc = json.loads(Path(path).read_text())
    if desc["magic"] != "APJFWv1" or desc["board_id"] != BOARD["board_id"]:
        raise ValueError("Package type or board ID mismatch")
    if desc["application_address"] != START or desc["max_image_size"] != CAPACITY:
        raise ValueError("Package flash layout mismatch")
    image = zlib.decompress(base64.b64decode(desc["image"], validate=True))
    vectors(image, START, END)
    if len(image) % 4 or len(image) != desc["image_size"]:
        raise ValueError("Package image size/alignment mismatch")
    if hashlib.sha256(image).hexdigest() != desc["image_sha256"] or crc(image) != desc["px4_crc32"]:
        raise ValueError("Package image hash or protocol CRC mismatch")
    return image, desc


def package(binary, elf, output):
    image = Path(binary).read_bytes()
    image += b"\xff" * (-len(image) % 4)
    _, reset = vectors(image, START, END)
    check_elf(elf, reset)
    desc = {
        "magic": "APJFWv1", "board_id": BOARD["board_id"], "board_revision": 0,
        "description": "SmartPrintCoreH7x Marlin PC0 PWM sequence",
        "summary": "Local custom board; not an ArduPilot vehicle image",
        "version": "1.0", "application_address": START, "max_image_size": CAPACITY,
        "image_size": len(image), "image_sha256": hashlib.sha256(image).hexdigest(),
        "px4_crc32": crc(image), "image": base64.b64encode(zlib.compress(image, 9)).decode("ascii"),
    }
    Path(output).write_text(json.dumps(desc, indent=2) + "\n")
    verify(output)
    return desc


def combine(bootloader, apj, output):
    boot = Path(bootloader).read_bytes()
    vectors(boot, BASE, START)
    image, _ = verify(apj)
    combined = boot + b"\xff" * (START - BASE - len(boot)) + image
    Path(output).write_bytes(combined)
    return len(combined)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("package", help="Create a validated uploader.py APJ file")
    create.add_argument("--bin", required=True)
    create.add_argument("--elf", required=True)
    create.add_argument("--out", required=True)
    check = commands.add_parser("verify", help="Validate package identity, vectors, hash and CRC")
    check.add_argument("apj")
    initial = commands.add_parser("combine", help="Create the initial SWD/ROM-DFU install image")
    initial.add_argument("--bootloader", required=True)
    initial.add_argument("--apj", required=True)
    initial.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        if args.command == "package":
            desc = package(args.bin, args.elf, args.out)
            print(f"PASS: board {desc['board_id']}, application 0x{START:08x}, {desc['image_size']}/{CAPACITY} bytes")
        elif args.command == "verify":
            image, desc = verify(args.apj)
            print(f"PASS: board {desc['board_id']}, {len(image)} bytes, PX4 CRC {desc['px4_crc32']:08x}")
        else:
            size = combine(args.bootloader, args.apj, args.out)
            print(f"PASS: initial install at 0x{BASE:08x}, {size}/{BOARD['flash_size']} bytes")
    except (ValueError, KeyError, OSError, struct.error, zlib.error) as error:
        parser.exit(1, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
