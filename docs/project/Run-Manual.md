# Run Manual

This task only compiles firmware. It does not upload or run it on the board.

Use the existing board-specific upload procedure after confirming the MCU and flash layout. The environment declares ST-Link, a zero bootloader offset and flash address 0x08000000. These settings have not been validated against connected hardware in this task.
