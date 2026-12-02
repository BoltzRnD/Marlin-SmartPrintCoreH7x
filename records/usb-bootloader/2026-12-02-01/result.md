# USB bootloader delivery result

Software build and package checks: PASS. Hardware first installation, reset/handoff, USB enumeration and uploader transfer: NOT TESTED.

Official upstream revision ed68f4e6aa8e8657f524dfa33469372694758793 plus archived changes: Waf missing-bin-group guard and25MHz HSE clock branch for the H723 type2 profile. PLL VCOs400/800/384MHz retained. Source archive includes GPL license, exact submodule sources and custom board definition.

Bootloader flash18204bytes, BSS12008bytes. Reserved bootloader partition131072bytes. Application binary241028bytes, available393216bytes. Combined initial image372100bytes of524288. Initial address0x08000000; application address0x08020000. Private local board ID60000; USB VID1209/PID5741. All three solenoid GPIOs generated as push-pull LOW; PC0 input/no internal pulls. Application retains the 2/2/2-second PWM sequence and USB/UART G-code interfaces.

Upstream uploader parsed APJ and matched CRC0x50221065. Delivery checks passed package/hash/CRC, bootloader vectors and ELF entry, combined layout, generated GPIO configuration, and rejection of wrong-board/corrupt packages and a standalone application through ELF address checks. No physical output test or flash operation was performed. First-install instructions and future uploader.py command are in bootloader/README.md. Connection-method question is pending before hardware installation.
