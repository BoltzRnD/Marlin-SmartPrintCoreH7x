# Run Manual

Build the Android APK, install it on an Android 10+ device, join the PW-Link hotspot and establish a working M115 exchange before running a sequence. No physical actuator sequence is authorized merely by building or testing this app.

A physical PW-Link and Android device are required for end-to-end Wi-Fi validation. Simulator results must be labeled as such. Flashing firmware is a separate step from building.

Latest APK is installed on the connected Samsung SM-S921E. First-install values are 2.00 seconds each. Join CUAVWLink_41224a (default password cuavwlink); the app will check M115. Flash the UART57600 firmware from iteration 01 first. Phone must remain unlocked for UI automation. No physical sequence has been tested.
