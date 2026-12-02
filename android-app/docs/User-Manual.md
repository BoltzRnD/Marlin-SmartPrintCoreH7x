# User Manual

Connect PW-Link to the controller as described in the wiring record. Join its hotspot through the app's connection flow, wait for the controller check, set X/Y/Z using sliders or seconds fields, then press Trigger once.

Sequence: S0 ON X seconds -> S0 OFF/wait Y seconds -> S1 ON Z seconds -> S1 OFF. Each value is 0-10 seconds. Marlin runs the timing onboard. A Wi-Fi disconnect does not cancel an already received sequence.

Do not reconnect and retrigger an uncertain run: the app does not automatically resend actuator sequences after a timeout. A completion message means the controller reached the end marker; lack of a completion message does not prove the sequence did not execute.

First-install defaults: X=2.00 s, Y=2.00 s, Z=2.00 s. Sliders and text fields cover 0.00–10.00 seconds in 0.01-second steps; valid edits are saved for the next launch. The detected user hotspot is CUAVWLink_41224a.
