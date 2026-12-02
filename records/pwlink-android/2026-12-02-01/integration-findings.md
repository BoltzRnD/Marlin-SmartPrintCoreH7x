# PW-Link integration findings

2026-12-02. Source configuration changes are prepared; hardware verification remains separate.

## Wiring

| Controller | PW-Link |
| --- | --- |
| UART2 TX / PA2 | RX |
| UART2 RX / PA3 | TX |
| GND | GND |
| Regulated 5 V supply | 5 V power input |

Use the board's actual UART2 connector/pads and the module's labeled DATA pins. UART logic is 3.3 V TTL; the module's 5 V power rating does not mean a 5 V UART signal should be applied to the STM32. Do not use RS-232 voltage levels. No RTS/CTS is needed. Do not assume cable colors or connector numbering; manufacturer pinout image is linked below.

## Required firmware changes

1. UART2 PA2/PA3 was already selected; change its 250000 baud rate to 57600, matching CUAV's documented default. Stock specifications also mention adaptive 115200 support, but 250000 is not listed.
2. Preserve native USB as SERIAL_PORT_2=-1, with BAUDRATE_2=250000 for the known terminal setting. USB CDC ignores baud in the underlying core.
3. Preserve native MANUAL_SOLENOID_CONTROL: S0 PA10, S1 PE1, S2 PB11.
4. Remove PA10 USB-ID alternate-function initialization from the custom H723ZE USB map. Device-only USB uses PA11/PA12 and does not need ID; PA10 must remain the solenoid GPIO after USB startup.

No Wi-Fi stack is needed in Marlin: PW-Link bridges the existing UART. No MAVLink framing is added to G-code.

## Network behavior to verify on the real module

Manufacturer documents UDP and ground-station receive port 14550, default hotspot CUAVWlink_XXXXXX and password cuavwlink. ArduPilot documents default gateway 192.168.4.1. The app listens on 14550 and supports the actual bridge peer port, learned from valid G-code replies or entered in connection settings. It must receive M115/FIRMWARE_NAME before enabling Trigger.

The manufacturer describes transparent serial transmission, but exact raw ASCII forwarding and adaptive-baud behavior of the user's stock firmware have not been verified. If Wi-Fi connects but M115 cannot pass in both directions, hardware/bridge behavior must be tested before actuation. Do not claim a successful Wi-Fi link from SSID association alone.

## Sequence transport

Send the complete bounded macro as one UDP payload, with native M380/M381 and G4 commands plus an identifiable completion marker. The controller owns timing; the phone does not wait X/Y/Z and send separate OFF packets. UDP loss or duplicate transmission remains possible; never automatically retry an actuator macro. A missing completion reply means uncertain outcome. S2 is not used by the requested sequence.

## Sources

- CUAV specifications: https://doc.cuav.net/en/link/pw-link/
- CUAV wiring/hotspot/UDP tutorial: https://doc.cuav.net/en/link/pw-link/use-tutorial.html
- CUAV pinout image: https://doc.cuav.net/assets/link/pw-link/pw-link-pinouts.png
- ArduPilot PW-Link page (manufacturer-supported vehicle ecosystem): https://ardupilot.org/plane/docs/common-cuav-pwlink.html
- Android local-only Wi-Fi API: https://developer.android.com/develop/connectivity/wifi/wifi-bootstrap
- Android Network.bindSocket: https://developer.android.com/reference/android/net/Network
