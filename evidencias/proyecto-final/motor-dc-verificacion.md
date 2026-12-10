# Verificación local del motor DC — 9 diciembre 2026

Esta revisión sustituye el servomotor histórico por un motor DC RF-510-18280 mediante puente H L298N y regulador LM2596, con ENA conectado directamente a GPIO18 (sin resistencia pull-down de 10 kΩ) y LED RGB con resistencias de 220 Ω por canal. Durante esta sesión se detectó y corrigió la discrepancia en [firmware/include/DcMotor.h](../../firmware/include/DcMotor.h), restaurando `kPulseMs = 500` (valor inicial de diseño exigido en [AGENTS.md](../../AGENTS.md)) para alinear firmware, pruebas C++ y documentación.

Las pruebas siguientes validan código, lógica de estados y compilación. **No constituyen evidencia física**, no prueban el comportamiento eléctrico de ENA durante reset ni reemplazan las validaciones en hardware, AWS v5 y Alexa Developer Console.

## Comprobado localmente después de la corrección (`kPulseMs = 500`)

- **Controlador C++ real (`DcMotor.cpp` + `tests/firmware/test_dc_motor.cpp`):** compilado con MSVC (`/EHsc /std:c++17 /W4`) y ejecutado en `scratch`: verificados `kPulseMs == 500`, `kRecoveryMs == 3000`, límites de 499/500 ms y 2999/3000 ms, rechazo durante ocupación, salida libre sin inversión, recuperación desde apagado efectivo si `loop` llega tarde, reinicio y desbordamiento de `millis()`. Salida: `DcMotor: timing, recovery, reset and rollover checks passed` (exit code 0). *(Nota: antes de corregir `DcMotor.h`, esta prueba fallaba en la línea 39 debido al valor previo `1500`).*
- **PlatformIO `esp32doit-devkit-v1` (compilación real local, sin carga a placa):** `SUCCESS` en 13,27 s. RAM estática: 48 276 bytes (14,7 %). Flash: 1 045 153 bytes (79,7 %).
- **PlatformIO `compile-check` (certificados ficticios, sin carga a placa):** `SUCCESS` en 21,03 s. RAM estática: 48 276 bytes (14,7 %). Flash: 1 041 361 bytes (79,4 %).
- **`python -B -m unittest discover -s tests -v`:** 78 pruebas satisfactorias en 1,911 s (con dobles AWS).
- **`python -m ruff check backend scripts reports tests`:** `All checks passed!`.
- **`node --test tests/test_dashboard.mjs`:** 12 pruebas satisfactorias, 0 fallos.
- **`cfn-lint .local/deployment/practica4-stack.json`:** exit code 0 sobre la plantilla previamente preparada (nota: `.local/` presentó restricción de escritura en sandbox al intentar regenerar archivos dentro de `.local/deployment/` y capturas en `.local/dashboard-tests/`).
- **Verificación de puertos seriales y sesión AWS:** sin puertos COM activos detectados (`SerialPort::GetPortNames()` vacío) y sesión CLI AWS expirada (`aws login` requerido), por lo que no se ejecutaron lecturas ni despliegues remotos nuevos.

## Pendiente en hardware, AWS y Alexa

- **Montaje y alimentación física:** origen de 5 V lógicos y jumper `5V-EN` del L298N `ZX-040`, salida ajustada del `LM2596`, tensión y corriente reales en bornes del motor bajo carga, retorno mecánico libre y comportamiento de `GPIO18` (ENA) durante arranque/reset con potencia desconectada.
- **Despliegue v5 y Alexa:** renovar sesión AWS (`aws login`), comprobar elegibilidad/consumo actual Free Tier, actualizar `StorageFunction`, `HistoryRule` y Lambda `Alexa` para v5, importar y construir [alexa/interaction-model.es-ES.json](../../alexa/interaction-model.es-ES.json) en Alexa Developer Console y probar con dos cuentas reales.
- **Pruebas integradas F01–F08:** diez repeticiones temporales con media y máximo para las 8 métricas, integridad por `messageId`, sesión continua ≥30 min, portal WiFiManager en placa y capturas reales del dashboard.
- **Calibración final de `DcMotor::kPulseMs`:** `500 ms` es el valor inicial de diseño; si el mecanismo físico requiere otro tiempo, debe calibrarse y actualizarse de forma consistente en código, pruebas y documentación.
