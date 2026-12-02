# Stock CUAV settings study - 2026-12-02
Status: official query protocol identified; physical settings query FAILED (no reply).

User requested checking stock CUAV settings before considering replacement firmware. No module setting was written, no reset performed, and no module firmware flashed.

Official tutorial: https://doc.cuav.net/en/link/pw-link/use-tutorial.html
Official APK: https://fw.cuav.net/apk/HFlight.apk
APK package org.droidplanner.android; HFlight-v4.4.0, versionCode 440, targetSDK 22. Retained locally in artifacts; not installed on the phone. Offline APKAnalyzer output is preserved as smali snapshots.

WlinkSettingsActivity$2 sends ASCII wifilink -q. $6 sends to 192.168.4.1 UDP 14520 using an ephemeral DatagramSocket. $7 receives on that socket. $5 parses comma-separated SSID, password and channel; the UI also displays version. This is distinct from documented telemetry UDP 14550. The settings UI does not expose a UART baud control.

First phone run at 16:20:18 used local port 14550; no reply. Second at 16:21:47 used an ephemeral port to match HFlight; no reply. The app bound its socket to Android Wi-Fi network 848 with 192.168.4.2/24 on CUAVWLink_41224a. Both builds passed tests, APK assembly and lint. stock-query-log.txt contains both runs (plus earlier historical loopback entries). No STOCK_REPLY was received. Therefore actual module firmware version/channel/baud cannot be reported as verified. This does not establish a hardware defect or MAVLink-only behavior.

Installed diagnostic APK retained in artifacts; stock query and heartbeat flags default false. App force-stopped and relaunched without flags afterward. Module TX/RX loopback remains connected pending user action. No actuator commands sent.

Source baseline f9eefbe8a117993189d635743f41b129a95c6065 plus source-diff.patch. Next useful stock-only check: module power cycle, then repeat read-only query. Architecture unchanged.
