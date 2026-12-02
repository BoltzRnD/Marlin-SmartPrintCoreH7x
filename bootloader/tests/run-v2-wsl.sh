#!/bin/bash
set -euo pipefail
/home/yatin/venv-ardupilot/bin/python3 bootloader/tests/generate-v2-fixtures.py
g++ -std=c++14 -Wall -Wextra -Werror bootloader/tests/mavlink_v2_test.cpp -o /tmp/smartprint-mavlink-v2-test
/tmp/smartprint-mavlink-v2-test
