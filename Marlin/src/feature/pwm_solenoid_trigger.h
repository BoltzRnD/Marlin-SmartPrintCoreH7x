#pragma once

void pwm_solenoid_trigger_init();
void pwm_solenoid_trigger_tick();
void pwm_solenoid_trigger_cancel(bool force_off = true);
void pwm_solenoid_trigger_report();
