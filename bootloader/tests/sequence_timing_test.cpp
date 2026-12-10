#include "../../Marlin/src/feature/pwm_solenoid_sequence.h"

using S = PwmSolenoidSequence;

constexpr void frame(S &s, uint32_t &t, uint32_t width = 2000, uint32_t period = 20000) {
  t += period;
  s.sample(width, period, t);
  s.tick(t);
}

constexpr void start(S &s, uint32_t &t) {
  for (int i = 0; i < 3; ++i) frame(s, t, 1000);
  for (int i = 0; i < 3; ++i) frame(s, t, 2000);
}

constexpr bool startup_and_debounce() {
  S s; uint32_t t = 0;
  for (int i = 0; i < 10; ++i) frame(s, t);
  if (s.outputs() || s.armed) return false;
  frame(s, t, 1000); frame(s, t, 1000);
  if (s.armed) return false;
  frame(s, t, 1500); // neutral breaks consecutive low samples
  frame(s, t, 1000); frame(s, t, 1000); frame(s, t, 1000);
  if (!s.armed) return false;
  frame(s, t); frame(s, t);
  if (s.stage != S::IDLE) return false;
  frame(s, t);
  return s.stage == S::S0_ON && s.outputs() == 1 && !s.armed;
}

constexpr bool timing_and_no_repeat(uint32_t initial) {
  S s; uint32_t t = initial; start(s, t);
  for (int i = 1; i <= 1100; ++i) {
    frame(s, t);
    const S::Stage expected = i < 500 ? S::S0_ON : i < 600 ? S::WAIT : i < 1100 ? S::S1_ON : S::IDLE;
    if (s.stage != expected || s.outputs() == 3) return false;
  }
  for (int i = 0; i < 400; ++i) frame(s, t);
  if (s.stage != S::IDLE || s.armed) return false;
  start(s, t);
  return s.stage == S::S0_ON;
}

constexpr bool failures() {
  for (int phase = 0; phase < 3; ++phase) {
    S s; uint32_t t = 0; start(s, t);
    for (int i = 0; i < (phase == 0 ? 0 : phase == 1 ? 500 : 600); ++i) frame(s, t);
    s.tick(t + 250001);
    if (s.stage != S::IDLE || s.outputs() || s.armed) return false;
    frame(s, t); // high alone cannot restart
    if (s.stage != S::IDLE) return false;
  }
  S s; uint32_t t = 0; start(s, t);
  frame(s, t, 2200);
  if (s.outputs() || s.armed) return false;
  start(s, t); frame(s, t, 2000, 5000); // non-servo frequency
  if (s.outputs()) return false;
  start(s, t); s.tick(t, false); // stopped firmware
  if (s.outputs() || s.armed) return false;
  start(s, t); s.sample(2000, 20000, t + 300000); // gap hidden by fresh sample
  return s.outputs() == 0 && !s.armed;
}

constexpr bool low_during_run_does_not_rearm() {
  S s; uint32_t t = 0; start(s, t);
  for (int i = 0; i < 1100; ++i) frame(s, t, 1000);
  if (s.armed || s.stage != S::IDLE) return false;
  for (int i = 0; i < 10; ++i) frame(s, t);
  return s.stage == S::IDLE;
}

constexpr bool delayed_service_preserves_off_stage() {
  S s; uint32_t t = 0; start(s, t);
  // New valid samples keep signal alive while the output task is delayed.
  for (int i = 0; i < 620; ++i) {
    t += 20000;
    s.sample(2000, 20000, t);
  }
  s.tick(t);
  return s.stage == S::WAIT && s.outputs() == 0 && s.phase_start == t;
}

constexpr bool thresholds_and_timeout_boundary() {
  S s; uint32_t t = 0;
  for (int i = 0; i < 3; ++i) frame(s, t, 1200);
  if (!s.armed) return false;
  for (int i = 0; i < 3; ++i) frame(s, t, 1799);
  if (s.outputs()) return false;
  for (int i = 0; i < 3; ++i) frame(s, t, 1800);
  if (s.outputs() != 1) return false;
  s.tick(t + 250000);
  if (s.outputs() != 1) return false;
  s.tick(t + 250001);
  if (s.outputs()) return false;
  for (int i = 0; i < 3; ++i) frame(s, t, 900, 10000);
  if (!s.armed) return false;
  for (int i = 0; i < 3; ++i) frame(s, t, 2100, 30000);
  return s.outputs() == 1;
}

static_assert(startup_and_debounce(), "startup / low arming / 3-pulse debounce");
static_assert(timing_and_no_repeat(0), "10s/2s/10s sequence, held-high lockout, rearm");
static_assert(timing_and_no_repeat(0xFFFF0000UL), "micros rollover");
static_assert(failures(), "loss in all stages / invalid pulses / stop / hidden gap");
static_assert(low_during_run_does_not_rearm(), "low while busy cannot queue a trigger");
static_assert(delayed_service_preserves_off_stage(), "delayed service cannot skip OFF wait");
static_assert(thresholds_and_timeout_boundary(), "pulse thresholds / accepted endpoints / timeout boundary");

