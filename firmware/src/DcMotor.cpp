#include "DcMotor.h"

void DcMotor::begin() {
  digitalWrite(kEnablePin, LOW);
  pinMode(kEnablePin, OUTPUT);
  digitalWrite(kIn1Pin, LOW);
  digitalWrite(kIn2Pin, LOW);
  pinMode(kIn1Pin, OUTPUT);
  pinMode(kIn2Pin, OUTPUT);
  // Un reinicio también debe dejar tiempo al retorno mecánico.
  phase_ = Phase::Recovering;
  started_ = millis();
}

bool DcMotor::start() {
  if (phase_ != Phase::Idle) return false;
  digitalWrite(kIn1Pin, HIGH);
  digitalWrite(kIn2Pin, LOW);
  digitalWrite(kEnablePin, HIGH);
  started_ = millis();
  phase_ = Phase::Powered;
  return true;
}

bool DcMotor::update() {
  const uint32_t now = millis();
  if (phase_ == Phase::Powered && now - started_ >= kPulseMs) {
    digitalWrite(kEnablePin, LOW);  // Salida libre, nunca frenado ni inversión.
    started_ = millis();  // Recuperación desde la deshabilitación efectiva.
    phase_ = Phase::Recovering;
    return true;
  }
  if (phase_ == Phase::Recovering && now - started_ >= kRecoveryMs) {
    phase_ = Phase::Idle;
    return true;
  }
  return false;
}

const char* DcMotor::state() const {
  switch (phase_) {
    case Phase::Powered: return "powered";
    case Phase::Recovering: return "recovering";
    default: return "idle";
  }
}
