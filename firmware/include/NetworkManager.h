#pragma once

#include <Arduino.h>
#include <WiFiManager.h>
#include <atomic>

// La tarea posee WiFiManager. El loop nunca procesa HTTP ni espera asociación.
class NetworkManager {
 public:
  bool begin();
  void tick();
  bool ready() const;

 private:
  WiFiManager manager;
  std::atomic<bool> reopen{false};
  std::atomic<bool> portal{false};
  TaskHandle_t task = nullptr;
  char command[16]{};
  size_t commandLength = 0;
  bool overflow = false;
  static void runTask(void* context);
  void run();
};
