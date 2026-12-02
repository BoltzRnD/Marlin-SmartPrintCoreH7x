# Developer Manual

Keep the architecture fixed without consent. Follow root docs/project/Project-Tasklist.md in order. Do not add features beyond the requested Wi-Fi macro controller.

Never represent UDP send success as actuator completion. Require M115 for readiness and a unique end marker for completion. Do not automatically retry a macro: UDP retries can duplicate actuator operation. Test 0/10 second limits, decimal conversion, command ordering, invalid input and completion/error states.

Preserve every test/build attempt under records/pwlink-android with inputs, source revision, logs, results and SHA256 manifests. Preserve large APK/firmware binaries locally outside caches, even if excluded from Git.

Diagnostic intent flags default false: `loopback_probe` adds a MAVLink heartbeat only for disconnected module loopback testing; `stock_query` sends only `wifilink -q` to UDP14520 from an ephemeral, Wi-Fi-bound socket. It logs replies with password field redacted. Neither diagnostic establishes controller readiness. Relaunch without extras after testing. Stock query is based on the official HFlight APK; archived evidence is in iteration07.
