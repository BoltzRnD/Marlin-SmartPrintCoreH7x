#!/bin/bash
set -euo pipefail
g++ -std=c++14 -Wall -Wextra -Werror bootloader/tests/mavlink_bootloader_test.cpp -o /tmp/smartprint-mavlink-boot-test
/tmp/smartprint-mavlink-boot-test
