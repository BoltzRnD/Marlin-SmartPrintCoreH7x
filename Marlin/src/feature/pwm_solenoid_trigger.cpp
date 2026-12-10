#include "../inc/MarlinConfig.h"

#if ENABLED(PWM_SOLENOID_TRIGGER)

#if DISABLED(MANUAL_SOLENOID_CONTROL) || !PIN_EXISTS(PWM_SOLENOID_TRIGGER) || !PINS_EXIST(SOL0, SOL1)
  #error "PWM_SOLENOID_TRIGGER requires manual solenoids 0/1 and a dedicated input pin."
#endif

#include "pwm_solenoid_trigger.h"
#include "pwm_solenoid_sequence.h"
#include "solenoid.h"
#include "../MarlinCore.h"

namespace {
  volatile uint32_t rise_us = 0, frame_us = 0, width_us = 0, sample_us = 0, serial = 0;
  volatile bool have_rise = false, awaiting_fall = false;
  uint32_t consumed = 0;
  PwmSolenoidSequence sequence;

  void capture_edge() {
    const uint32_t now = micros();
    if (READ(PWM_SOLENOID_TRIGGER_PIN)) {
      frame_us = have_rise ? uint32_t(now - rise_us) : 0;
      rise_us = now;
      have_rise = awaiting_fall = true;
    }
    else if (awaiting_fall) {
      width_us = uint32_t(now - rise_us);
      sample_us = now;
      awaiting_fall = false;
      ++serial;
    }
  }
}

void pwm_solenoid_trigger_init() {
  disable_solenoid(0);
  disable_solenoid(1);
  sequence.reset();
  // FT_ha 5V tolerance requires both internal pulls disabled (DS13313 Rev5).
  // Use external input bias if needed; verify the board connector circuit.
  SET_INPUT(PWM_SOLENOID_TRIGGER_PIN);
  attachInterrupt(digitalPinToInterrupt(PWM_SOLENOID_TRIGGER_PIN), capture_edge, CHANGE);
  SERIAL_ECHOLNPGM("PWM PC0: 1000us arm, 2000us trigger, 10s/2s/10s, loss=OFF");
}

void pwm_solenoid_trigger_cancel(const bool force_off) {
  const bool running = sequence.stage != PwmSolenoidSequence::IDLE;
  sequence.reset();
  if (force_off || running) {
    disable_solenoid(0);
    disable_solenoid(1);
  }
}

void pwm_solenoid_trigger_report() {
  uint32_t width, period, at, count;
  {
    CRITICAL_SECTION_START();
    width = width_us;
    period = frame_us;
    at = sample_us;
    count = serial;
    CRITICAL_SECTION_END();
  }
  SERIAL_ECHOLNPGM("PWM PC0 width_us=", width, " period_us=", period,
                   " age_us=", count ? uint32_t(micros() - at) : uint32_t(-1),
                   " armed=", sequence.armed, " stage=", uint8_t(sequence.stage));
}

void pwm_solenoid_trigger_tick() {
  uint32_t count, width, period, at;
  {
    CRITICAL_SECTION_START();
    count = serial;
    width = width_us;
    period = frame_us;
    at = sample_us;
    CRITICAL_SECTION_END();
  }
  const auto previous = sequence.stage;
  if (count != consumed) {
    // Dropped samples cannot establish consecutive commands or preserve a run.
    if (uint32_t(count - consumed) > 1) sequence.reset();
    consumed = count;
    sequence.sample(width, period, at);
  }
  sequence.tick(micros(), IsRunning());
  if (sequence.stage == previous) return;

  // Break before make. PC0 owns S0/S1 only during the triggered sequence.
  disable_solenoid(0);
  disable_solenoid(1);
  if (sequence.outputs() & 1) enable_solenoid(0);
  if (sequence.outputs() & 2) enable_solenoid(1);
  SERIAL_ECHOLNPGM("PWM sequence stage ", uint8_t(sequence.stage));
}

#endif
