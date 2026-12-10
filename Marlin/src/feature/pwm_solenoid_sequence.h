#pragma once

#include <stdint.h>

// The same state machine is exercised by compile-time tests under C++14.
#if __cplusplus >= 201402L
  #define PWM_SEQUENCE_CONSTEXPR constexpr
#else
  #define PWM_SEQUENCE_CONSTEXPR
#endif

class PwmSolenoidSequence {
public:
  enum Stage : uint8_t { IDLE, S0_ON, WAIT, S1_ON };
  Stage stage = IDLE;
  bool armed = false, has_signal = false;
  uint8_t low_count = 0, high_count = 0;
  uint32_t last_valid = 0, phase_start = 0;

  PWM_SEQUENCE_CONSTEXPR void reset() {
    stage = IDLE;
    armed = has_signal = false;
    low_count = high_count = 0;
  }

  PWM_SEQUENCE_CONSTEXPR void sample(uint32_t width, uint32_t period, uint32_t at) {
    // Restrict this input to ordinary approximately 50Hz servo PWM.
    if (width < 900 || width > 2100 || period < 10000 || period > 30000) {
      reset();
      return;
    }
    // A long gap must disarm even if a new valid pulse arrives before tick().
    if (has_signal && uint32_t(at - last_valid) > 250000UL) reset();
    last_valid = at;
    has_signal = true;
    if (stage != IDLE) return;
    if (width <= 1200) {
      high_count = 0;
      if (low_count < 3) ++low_count;
      if (low_count == 3) armed = true;
    }
    else if (width >= 1800) {
      low_count = 0;
      if (high_count < 3) ++high_count;
      if (armed && high_count == 3) {
        armed = false;
        high_count = 0;
        stage = S0_ON;
        phase_start = at;
      }
    }
    else low_count = high_count = 0;
  }

  PWM_SEQUENCE_CONSTEXPR void tick(uint32_t now, bool operational = true) {
    if (!operational || !has_signal || uint32_t(now - last_valid) > 250000UL) {
      reset();
      return;
    }
    if (stage != IDLE && uint32_t(now - phase_start) >= (stage == WAIT ? 2000000UL : 10000000UL)) {
      stage = stage == S0_ON ? WAIT : stage == WAIT ? S1_ON : IDLE;
      // Start each stage when serviced: a delayed loop must not skip an OFF interval.
      phase_start = now;
      low_count = high_count = 0;
      armed = false;
    }
  }

  constexpr uint8_t outputs() const { return stage == S0_ON ? 1 : stage == S1_ON ? 2 : 0; }
};

#undef PWM_SEQUENCE_CONSTEXPR
