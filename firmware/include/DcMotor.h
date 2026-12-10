#pragma once
#include <Arduino.h>

// L298N canal A. ENA directo a GPIO18, sin jumper ni resistencia externa.
// Sin polarización externa no se garantiza ENA bajo antes de begin()/en reset.
class DcMotor {
 public:
  static constexpr uint32_t kPulseMs = 500;  // Valor inicial de diseño; calibrar en hardware.
  static constexpr uint32_t kRecoveryMs = 3000;
  void begin();
  bool start();
  bool update();
  const char* state() const;
  bool enabled() const { return phase_ == Phase::Powered; }

 private:
  enum class Phase { Idle, Powered, Recovering };
  static constexpr int kEnablePin = 18;
  static constexpr int kIn1Pin = 19;
  static constexpr int kIn2Pin = 25;
  Phase phase_ = Phase::Recovering;
  uint32_t started_ = 0;
};
