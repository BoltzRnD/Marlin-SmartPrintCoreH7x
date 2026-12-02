# Developer Manual

Keep the architecture fixed without consent. Follow root docs/project/Project-Tasklist.md in order. Do not add features beyond the requested Wi-Fi macro controller.

Never represent UDP send success as actuator completion. Require M115 for readiness and a unique end marker for completion. Do not automatically retry a macro: UDP retries can duplicate actuator operation. Test 0/10 second limits, decimal conversion, command ordering, invalid input and completion/error states.

Preserve every test/build attempt under records/pwlink-android with inputs, source revision, logs, results and SHA256 manifests. Preserve large APK/firmware binaries locally outside caches, even if excluded from Git.
