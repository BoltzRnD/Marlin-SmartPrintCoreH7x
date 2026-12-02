# PC0 5V tolerance result

MCU PC0: YES, conditionally 5V tolerant as a digital input (FT_ha). Not a 5V analog-input rating. ST DS13313 Rev5 pages56,59,90,127; official PDF retained locally. Use only within supply-dependent operating limits, normal board power present, and both internal pulls off. Board connector conditioning/voltage rating remains UNKNOWN without schematic or measurement.

Corrected firmware: artifacts/firmware.bin (supersedes iteration02 for a 5V signal). SET_INPUT replaces SET_INPUT_PULLDOWN; STM32 interrupt setup preserves GPIO_NOPULL. Build PASS, native exit0; flash240172, RAM34800 bytes. Seven prior state-machine checks still apply; state logic unchanged. No physical voltage/waveform test. Consider external47k pulldown to GND if no suitable board input bias exists, after verifying the connector circuitry. Never connect the servo rail supply to the signal pin.

BIN SHA256: 76d8d46889bab83f84d8579d597d49e2cf8465fec942ed72357a6de7827b9fde
