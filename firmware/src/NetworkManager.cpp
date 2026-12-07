#include "NetworkManager.h"

#ifdef AMBIENTADOR_COMPILE_CHECK
#include "portal_secrets.example.h"
#else
#include "portal_secrets.h"
#endif

bool NetworkManager::begin() {
  static_assert(sizeof(PORTAL_PASSWORD) >= 9 && sizeof(PORTAL_PASSWORD) <= 64,
                "La clave del AP debe tener entre 8 y 63 caracteres");
  return xTaskCreatePinnedToCore(runTask, "network-portal", 8192, this, 1, &task, 0) == pdPASS;
}

bool NetworkManager::ready() const {
  return task != nullptr && !portal.load() && WiFi.status() == WL_CONNECTED;
}

void NetworkManager::tick() {
  // Lectura acotada y sin readStringUntil: nunca espera al operador.
  for (int count = 0; count < 32 && Serial.available(); ++count) {
    const char input = Serial.read();
    if (input == '\n' || input == '\r') {
      command[commandLength] = '\0';
      if (!overflow && strcmp(command, "WIFI") == 0) reopen.store(true);
      commandLength = 0;
      overflow = false;
    } else if (commandLength < sizeof(command) - 1) {
      command[commandLength++] = input;
    } else {
      overflow = true;
    }
  }
}

void NetworkManager::runTask(void* context) {
  static_cast<NetworkManager*>(context)->run();
}

void NetworkManager::run() {
  manager.setDebugOutput(false);  // No registrar redes, contraseñas ni cuerpos HTTP.
  manager.setConfigPortalBlocking(false);
  manager.setConnectTimeout(10);
  manager.setSaveConnectTimeout(10);
  manager.setConfigPortalTimeout(180);
  manager.setBreakAfterConfig(false);
  std::vector<const char*> menu = {"wifi", "exit"};
  manager.setMenu(menu);
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin();  // Solo credenciales persistidas por el portal/SDK.
  char apName[32];
  snprintf(apName, sizeof(apName), "Ambientador-%06lx",
           static_cast<unsigned long>(ESP.getEfuseMac() & 0xffffff));
  uint32_t disconnectedAt = millis();
  uint32_t portalStarted = 0;
  bool wasConnected = false;
  bool firstAttempt = true;
  for (;;) {
    const uint32_t now = millis();
    const bool connected = WiFi.status() == WL_CONNECTED;
    if (connected && !wasConnected) Serial.printf("NETWORK_CONNECTED t=%lu\n", now);
    if (!connected && wasConnected) {
      disconnectedAt = now;
      Serial.printf("NETWORK_DISCONNECTED t=%lu\n", now);
    }
    wasConnected = connected;
    const bool requested = reopen.exchange(false);
    const bool noCredentials = firstAttempt && WiFi.SSID().isEmpty();
    firstAttempt = false;
    if (!portal.load() && (requested || noCredentials ||
                           (!connected && now - disconnectedAt >= 30000))) {
      portal.store(true);  // Suspende intentos MQTT antes de abrir AP.
      portalStarted = now;
      manager.startConfigPortal(apName, PORTAL_PASSWORD);
      Serial.printf("PORTAL_OPEN t=%lu; USB WIFI para reabrir\n", now);
    }
    if (portal.load()) {
      manager.process();  // Puede esperar asociación; aislado del control de actuadores.
      if (millis() - portalStarted >= 180000) manager.stopConfigPortal();
      if (!manager.getConfigPortalActive()) {
        portal.store(false);
        disconnectedAt = millis();
        Serial.printf("PORTAL_CLOSED t=%lu\n", disconnectedAt);
      }
    }
    vTaskDelay(pdMS_TO_TICKS(10));  // Solo cede la tarea de red.
  }
}
