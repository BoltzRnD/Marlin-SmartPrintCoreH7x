# MAVLink reboot-to-bootloader - 2026-12-02
User requested ArduPilot-compatible reboot commands and fixed delivery filenames. Builds published to builds/ and overwritten there; no new per-build delivery folder.

Implemented a receive-only unsigned MAVLink1/2 COMMAND_LONG decoder for command246,param1=3,target system0/1,component0/1. CRC extra152, per-port framing, signed/incompatible flags rejected, partial-frame timeout100ms. Normal ASCII passes through. Solenoids0/1/2 OFF before writing RTC_BOOT_HOLD=0xb0070001 to RTC BKP0R and resetting. Explicit RTC APB clock and backup access enabled. Feature compiled only into offset bootloader environment. No COMMAND_ACK/heartbeat/full MAVLink support claimed.

Tests use the exact two hardcoded reboot packets from upstream uploader.py. Both passed; corrupt CRC and incomplete-frame recovery passed. Independent pymavlink v20 fixtures initially failed for broadcast: MAVLink2 trims zero command high byte too. Corrected zero-extension and minimum length29. Retest passed valid normal/broadcast and wrong-target/command/normal-reboot rejection. Original failed log retained. No physical reset/upload test performed.

Status: final build PASS/native exit0; published fixed builds/ files. Flash240724bytes, RAM usage recorded in build log; application binary241580bytes. Physical command/reset/USB transfer NOT TESTED.
