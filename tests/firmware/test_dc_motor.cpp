// Ejecuta el controlador real con reloj y GPIO simulados, sin cargar hardware.
#include "DcMotor.h"
#include <cassert>
#include <cstring>
#include <iostream>

static uint32_t clockMs = 0;
static int pins[40] = {};
uint32_t millis() { return clockMs; }
void digitalWrite(int pin, int value) { pins[pin] = value; }
void pinMode(int, int) {}

static void expectState(const DcMotor& motor, const char* state, bool enabled) {
  assert(std::strcmp(motor.state(), state) == 0);
  assert(motor.enabled() == enabled);
  assert(pins[18] == (enabled ? HIGH : LOW));
}

static void exercise(uint32_t start) {
  DcMotor motor;
  clockMs = start;
  motor.begin();
  expectState(motor, "recovering", false);
  assert(!motor.start());
  clockMs += 2999;
  assert(!motor.update());
  assert(!motor.start());
  ++clockMs;
  assert(motor.update());
  expectState(motor, "idle", false);
  assert(motor.start());
  expectState(motor, "powered", true);
  assert(pins[19] == HIGH && pins[25] == LOW);
  assert(!motor.start());
  clockMs += 499;
  assert(!motor.update());
  expectState(motor, "powered", true);
  ++clockMs;
  assert(motor.update());
  expectState(motor, "recovering", false);
  assert(pins[19] == HIGH && pins[25] == LOW);  // Sin inversión ni frenado.
  clockMs += 2999;
  assert(!motor.update());
  assert(!motor.start());
  ++clockMs;
  assert(motor.update());
  expectState(motor, "idle", false);
  assert(motor.start());
  // Si loop llega tarde, recuperar desde el apagado real, no el plazo ideal.
  clockMs += 700;
  assert(motor.update());
  clockMs += 2800;
  assert(!motor.update());
  assert(!motor.start());
  clockMs += 200;
  assert(motor.update());
  assert(motor.start());
  motor.begin();  // Reinicio durante pulso: salida deshabilitada y espera nueva.
  expectState(motor, "recovering", false);
  assert(!motor.start());
}

int main() {
  assert(DcMotor::kPulseMs == 500);
  assert(DcMotor::kRecoveryMs == 3000);
  exercise(0);
  exercise(UINT32_MAX - 3100);  // Desbordamiento durante el pulso.
  exercise(UINT32_MAX - 3600);  // Desbordamiento durante recuperación.
  exercise(UINT32_MAX - 100);   // Desbordamiento durante arranque.
  std::cout << "DcMotor: timing, recovery, reset and rollover checks passed\n";
}
