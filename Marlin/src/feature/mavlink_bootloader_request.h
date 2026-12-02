#pragma once
#include <stdint.h>

// Small receive-only MAVLink v1/v2 COMMAND_LONG decoder. No vehicle protocol.
class MavlinkBootloaderRequest {
  uint8_t bytes[64] = {};
  uint16_t count = 0, total = 0;
  uint32_t last = 0;
  static uint16_t accumulate(uint16_t crc, uint8_t byte) {
    uint8_t tmp = byte ^ uint8_t(crc);
    tmp ^= tmp << 4;
    return (crc >> 8) ^ (uint16_t(tmp) << 8) ^ (uint16_t(tmp) << 3) ^ (tmp >> 4);
  }
public:
  bool reboot = false;
  bool consume(uint8_t byte, uint32_t now) {
    reboot = false;
    if (count && uint32_t(now - last) > 100) count = total = 0;
    last = now;
    if (!count) {
      if (byte != 0xfe && byte != 0xfd) return false;
      bytes[count++] = byte;
      return true;
    }
    if (count < sizeof(bytes)) bytes[count] = byte;
    ++count;
    const bool v2 = bytes[0] == 0xfd;
    if (count == 2) total = bytes[1] + (v2 ? 12 : 8);
    if (v2 && count == 3 && (bytes[2] & 1)) total += 13;
    if (count < total) return true;
    const unsigned header = v2 ? 10 : 6, length = bytes[1];
    if (total <= sizeof(bytes) && length >= (v2 ? 29U : 33U) && length <= 33
        && (!v2 || bytes[2] == 0)
        && (v2 ? (bytes[7] == 76 && bytes[8] == 0 && bytes[9] == 0) : bytes[5] == 76)) {
      uint16_t crc = 0xffff;
      for (unsigned i = 1; i < header + length; ++i) crc = accumulate(crc, bytes[i]);
      crc = accumulate(crc, 152); // COMMAND_LONG CRC extra
      // MAVLink2 trims trailing zero payload bytes, including command high byte.
      uint8_t p[33] = {};
      for (unsigned i = 0; i < length; ++i) p[i] = bytes[header + i];
      reboot = uint8_t(crc) == bytes[header + length]
        && uint8_t(crc >> 8) == bytes[header + length + 1]
        && p[0] == 0 && p[1] == 0 && p[2] == 0x40 && p[3] == 0x40 // param1=3
        && p[28] == 246 && p[29] == 0 // MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN
        && (length <= 30 || p[30] <= 1) // broadcast or local system 1
        && (length <= 31 || p[31] <= 1); // broadcast or autopilot component 1
    }
    count = total = 0;
    return true;
  }
};
