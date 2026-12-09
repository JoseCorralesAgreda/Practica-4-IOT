#pragma once
#include <cstdint>
constexpr int LOW = 0;
constexpr int HIGH = 1;
constexpr int OUTPUT = 1;
uint32_t millis();
void digitalWrite(int pin, int value);
void pinMode(int pin, int mode);
