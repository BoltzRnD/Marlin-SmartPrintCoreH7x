# Current firmware builds

These same files are replaced for every new build. Test logs/journals remain under records; no new per-build delivery folder is created.

- initial-install.bin: complete corrected bootloader plus Marlin; flash at0x08000000 using ST-Link or confirmed ROM DFU.
- firmware.apj: subsequent application updates through uploader.py.
- application.bin/.elf: application linked at0x08020000.
- bootloader.bin/.elf: corrected bootloader at0x08000000.
- uploader.py: upstream PX4/ArduPilot uploader.
- SHA256SUMS.txt: current artifact hashes.

Example from this folder: python uploader.py --port COM9,COM10 firmware.apj. The bootloader-aware Marlin supports the uploader's MAVLink reboot request. Initial corrected bootloader installation is still required; an APJ update does not update the bootloader itself. USB enumeration/handoff/reboot must be tested on the actual board.

Publish after building: python bootloader/scripts/publish-build.py from the repository root. It validates layout and package before replacing files here.

Windows may assign different COM numbers to Marlin and the bootloader. Pass both explicitly, e.g. --port COM9,COM10 (replace them with the actual firmware and bootloader numbers). The uploader scans both; do not use COM* on Windows because this version only expands wildcard patterns on Unix. Close both serial monitors before uploading. A fixed single COM number will not follow the board to a different COM port.
