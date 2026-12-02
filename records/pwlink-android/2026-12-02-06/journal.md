# Module loopback study - 2026-12-02
Status: FAILED to receive loopback data; not a proven hardware failure.

User connected module TX directly to module RX, with controller signal wires disconnected. App used the Wi-Fi-bound Android socket, IP 192.168.4.2. ASCII probes and a valid MAVLink heartbeat on UDP 14550/14555 returned no data. The heartbeat diagnostic is opt-in and was disabled after testing. Preserving the existing Android network request fixes an app reconnection problem.

Android shell UDP results are INCONCLUSIVE: shell route lookup failed despite interface ping working. Do not use these as proof of a module fault. module-loopback-log.txt was overwritten during the second run; all-loopback-events.txt retains historical events. Failed attempts are retained.

User explicitly authorized one PC network switch. pc_loopback_probe.py performed an independent 10-second test on both ports, received no data, restored Airtel_gaur_7214 and deleted the temporary profile. See JSON for actual association and cleanup results. No actuator command was sent. Module configuration, protocol behavior, pin identification and hardware remain possible causes.

Source baseline: f9eefbe8a117993189d635743f41b129a95c6065 plus archived diagnostic changes. Both Android build logs report success. Physical sequence remains untested.
