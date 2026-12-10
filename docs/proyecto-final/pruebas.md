# Pruebas y validaciones del Proyecto Final

Vigente desde el 9 de diciembre de 2026: montaje con **motor DC RF-510-18280 + L298N + LM2596** y contrato **v5** ([motor-dc.md](motor-dc.md), [conexiones-circuito.md](conexiones-circuito.md)). Las evidencias anteriores del servomotor SG90 se conservan como antecedentes históricos y **no validan el montaje ni los tiempos actuales**.

---

## 1. Condiciones obligatorias de validación (§2.2 de `Proyecto_final.md`)

1. Toda medición temporal exige **al menos 10 repeticiones válidas** con el objeto físico, reportando **media y máximo**.
2. La **integridad del almacenamiento** se verifica **por identificador único (`messageId`)**, cruzando uno a uno los mensajes publicados en el monitor serie con los registros almacenados en DynamoDB (`scripts/analyze_evidence.py`).
3. Las mediciones se realizan con el **objeto físico**; cualquier requerimiento no medido físicamente se declara explícitamente **«No verificado»**.
4. Ninguna prueba automatizada o sintética se presenta como prueba física.

---

## 2. Resultados de pruebas automatizadas y compilación (ejecutadas el 9 de diciembre de 2026)

| Suite / herramienta | Comando ejecutado | Alcance | Resultado observado | Estado |
|---|---|---|---|---|
| **Controlador C++ (`DcMotor`)** | `cl /EHsc /std:c++17 /W4 ... tests/firmware/test_dc_motor.cpp firmware/src/DcMotor.cpp` | Lógica de estados `recovering/idle/powered`, `kPulseMs == 500`, `kRecoveryMs == 3000`, desbordamiento de `millis()`, reinicio y recuperación | Todos los `assert` aprobados tras alinear `kPulseMs = 500` | **Aprobado (lógica)** |
| **Compilación real ESP32** | `platformio run -d firmware -e esp32doit-devkit-v1` | Firmware completo con `WiFiManager 2.0.17` y `secrets.h` local (sin cargar placa) | `SUCCESS` (13,27 s); RAM 48 276 B (14,7 %), Flash 1 045 153 B (79,7 %) | **Aprobado (compilación)** |
| **Compilación `compile-check`** | `platformio run -d firmware -e compile-check` | Compilación con certificados ficticios (no apto para placa) | `SUCCESS` (21,03 s); RAM 48 276 B (14,7 %), Flash 1 041 361 B (79,4 %) | **Aprobado (compilación)** |
| **Pruebas Python (`unittest`)** | `./.venv/Scripts/python.exe -B -m unittest discover -s tests -v` | Backend Alexa, vinculación por código, validación/almacenamiento v4/v5, exportación, servidor local y herramientas de evidencia (con dobles AWS) | **78 / 78 OK** (1,911 s) | **Aprobado (simulado)** |
| **Análisis estático Python (`ruff`)** | `./.venv/Scripts/python.exe -m ruff check backend scripts reports tests` | Estilo, imports y calidad PEP 8 | `All checks passed!` | **Aprobado** |
| **Pruebas Dashboard JS** | `node --test tests/test_dashboard.mjs` | Zona horaria UTC−4, conteo de pulsos motor v5 y servo v4, deduplicación, huecos, TTL y descarte por arranque | **12 / 12 OK** (0 fallos) | **Aprobado (lógica UI)** |
| **Validación CloudFormation** | `./.venv/Scripts/cfn-lint.exe .local/deployment/practica4-stack.json` | Plantilla preparada de `HistoryTable`, `StorageFunction`, `HistoryRule` y `StorageRole` | Exit code 0 (sin errores) | **Aprobado** |
| **Prueba navegador Playwright** | `./.venv/Scripts/python.exe tests/browser_dashboard.py` | Renderizado Chromium con datos sintéticos v4/v5 | En sandbox falló al escribir captura en `.local/dashboard-tests/` (`PermissionError` ACL sobre `.local/`). Ejecutado previamente fuera de sandbox el 9 dic ([motor-dc-verificacion.md](../../evidencias/proyecto-final/motor-dc-verificacion.md)) | **Pendiente re-ejecución fuera de sandbox** |

---

## 3. Casos de prueba integrados F01–F08

### F01 — Sensores y montaje físico
- **Objetivo:** verificar lectura estable de PIR HC-SR501 y XKC-Y23A-NPN, indicación RGB verde/rojo y operación simultánea con el motor DC + L298N sin interferencias ni reinicios.
- **Requerimientos:** RF1, RF2, RF13, RNF (`level_to_rgb ≤ 1,2 s`).
- **Precondiciones:** alimentación 5 V lógica y `Vs` LM2596 verificadas con multímetro; ENA confirmado `LOW` tras `begin()`; recipiente no metálico compatible; PIR estabilizado 60 s.
- **Datos de prueba:** alternancia líquido suficiente / nivel bajo (≥10 veces) y estímulos PIR con el motor operando.
- **Procedimiento:** (1) Verificar voltajes estáticos y bajo carga. (2) Alternar nivel líquido 10 veces registrando transición RGB. (3) Provocar activación del motor DC observando ausencia de resets y retorno mecánico libre.
- **Resultado esperado:** RGB verde con líquido y rojo sin líquido; 10 mediciones `level_to_rgb` con media y máximo ≤ 1200 ms; sin reinicios del ESP32.
- **Resultado obtenido:** **No verificado** (sin objeto físico conectado en esta sesión).
- **Criterios de aceptación:** 10/10 transiciones correctas, `level_to_rgb` ≤ 1,2 s y 0 reinicios por caída de tensión.
- **Método de medición:** marcas temporales seriales / cronometraje sincronizado y multímetro / analizador lógico.
- **Evidencias:** fotos finales de montaje, log serial sanitizado y filas `level_to_rgb` en CSV.
- **Estado:** **No verificado**.

### F02 — Skill de Alexa y vinculación multiusuario (2 cuentas reales)
- **Objetivo:** validar vinculación por código autorizado (`VincularCodigoIntent`), consultas, comandos de modo/intervalo/activación y aislamiento entre dos cuentas reales de Alexa.
- **Requerimientos:** RF3–RF9, RF14, RNF (`voice_to_motor ≤ 5 s`).
- **Precondiciones:** `backend/lambda_function.py` actualizado para v5 en AWS; modelo [alexa/interaction-model.es-ES.json](../../alexa/interaction-model.es-ES.json) importado y construido en `es-ES`; dos cuentas reales con códigos generados vía `prepare_pairing.py`.
- **Datos de prueba:** códigos válidos e inválidos de 8 dígitos; frases de consulta (PIR, nivel, LED, motor, modo, intervalo), cambio de intervalo (p. ej. 10 s), activación por voz (10 repeticiones) y desvinculación.
- **Procedimiento:** (1) Vincular cuenta A a Thing A y cuenta B a Thing autorizado (o verificar rechazo de código ajeno). (2) Ejecutar todas las consultas y comandos en pestaña *Test*. (3) Repetir `ActivarIntent` 10 veces midiendo desde fin de petición hasta habilitación física del motor.
- **Resultado esperado:** aislamiento estricto por `userId`, rechazo de códigos vencidos/ajenos, convergencia `desired`/`reported` y 10 latencias `voice_to_motor` ≤ 5000 ms.
- **Resultado obtenido:** lógica cubierta en `test_backend.py` y `test_pairing.py` (78 tests Python); **prueba remota en Alexa Console con 2 cuentas y objeto físico: No verificado**.
- **Criterios de aceptación:** 100 % de intents válidos resueltos correctamente, 0 accesos cruzados entre cuentas y 10 muestras físicas ≤ 5 s.
- **Método de medición:** registro de timestamp de solicitud Alexa vs timestamp físico/serial de inicio del pulso motor.
- **Evidencias:** capturas sanitizadas de Alexa Test (cuentas A y B), Shadow anonimizado y CSV `voice_to_motor`.
- **Estado:** **No verificado**.

### F03 — Reglas de control en el Edge
- **Objetivo:** verificar automatización local PIR + intervalo, convivencia con voz, no repetición con PIR sostenido y no bloqueo ante nivel bajo (rojo).
- **Requerimientos:** RF1, RF5, RF12, RF13, RF14, RNF (`pir_to_motor ≤ 100 ms`).
- **Precondiciones:** PIR estabilizado 60 s; `automatic = true`; intervalo conocido (p. ej. 5–10 s).
- **Datos de prueba:** ≥10 flancos `LOW → HIGH` tras vencer intervalo; PIR sostenido en `HIGH`; comando de voz durante pulso/recuperación; recipiente con nivel bajo (rojo).
- **Procedimiento:** (1) Activar por flanco PIR 10 veces con motor `idle` e intervalo vencido. (2) Mantener PIR alto y comprobar que no dispara nuevo ciclo. (3) Enviar orden durante `powered`/`recovering` verificando no superposición. (4) Repetir activación PIR y por voz con LED rojo.
- **Resultado esperado:** 10 latencias `pir_to_motor` ≤ 100 ms; pulso de 500 ms y recuperación ≥3000 ms; nivel bajo nunca bloquea dosis.
- **Resultado obtenido:** lógica temporal validada en `DcMotor.cpp` (`test_dc_motor.cpp`); **ejecución física en placa: No verificado**.
- **Criterios de aceptación:** 10/10 respuestas ≤ 100 ms, 0 superposiciones, 0 bloqueos con LED rojo.
- **Método de medición:** analizador lógico / timestamps de interrupción o serial de `Ambientador::updateSensor` a `DcMotor::start`.
- **Evidencias:** serial sanitizado, osciloscopio/analizador si aplica y CSV `pir_to_motor`.
- **Estado:** **No verificado**.

### F04 — Almacenamiento e integridad en DynamoDB
- **Objetivo:** comprobar disparo de `HistoryRule` (v5), validación/deduplicación en `StorageFunction`, latencia de visibilidad real e integridad ≥99 % por `messageId`.
- **Requerimientos:** RF2, RF10, RF11, RF12, RNF (`storage_visibility ≤ 5 s`, integridad ≥99 %).
- **Precondiciones:** stack `ambientador-p4` actualizado con soporte v5; regla habilitada; reloj NTP sincronizado en PC y ESP32.
- **Datos de prueba:** eventos físicos reales de una ventana continua y 10 publicaciones aisladas para sondeo de visibilidad.
- **Procedimiento:** (1) Ejecutar `observe_storage.py` 10 veces sobre eventos físicos individuales con cola vacía. (2) Capturar serial de una ventana continua y exportar `Query` completo del mismo rango UTC. (3) Correr `analyze_evidence.py` para calcular `|P ∩ D| / |P|`.
- **Resultado esperado:** 10 latencias `storage_visibility` ≤ 5000 ms medidas por lectura consistente (sin usar `storedAtMs`); integridad ≥ 99 % por `messageId`; 0 duplicados.
- **Resultado obtenido:** validación/deduplicación verificadas en `test_storage.py` y `test_motor_contract.py`; **medición física v5: No verificado**.
- **Criterios de aceptación:** ≥99 % de IDs coincidentes, 10 muestras ≤ 5 s y descarte verificado de inválidos.
- **Método de medición:** `scripts/observe_storage.py` y `scripts/analyze_evidence.py`.
- **Evidencias:** salidas JSON de `observe_storage`, exportación completa DynamoDB, serial correspondiente e informe de `analyze_evidence`.
- **Estado:** **No verificado**.

### F05 — Caída de red, operación sin conexión y reconexión
- **Objetivo:** comprobar autonomía Edge sin WiFi/AWS, cola RAM de 32 registros, recuperación ≤ 30 s y aplicación única de `desired` emitido offline.
- **Requerimientos:** RF2, RF3, RF13, RNF (`reconnection ≤ 30 s`).
- **Precondiciones:** sistema estable en línea; modo e intervalo guardados en NVS.
- **Datos de prueba:** corte de WiFi durante 60 s con disparos PIR locales y orden `ActivarIntent` enviada durante la desconexión; prueba controlada de desborde de cola (>32 mensajes).
- **Procedimiento:** (1) Desconectar router/AP. (2) Generar ciclos Edge sin red y enviar orden `desired` desde Alexa. (3) Restablecer red y medir 10 veces el tiempo de reconexión hasta sincronizar Shadow y drenar cola. (4) Verificar en serial que `activationId` no se repite al reiniciar.
- **Resultado esperado:** control Edge activo sin red, `desired` pendiente aplicado una vez al volver, drenaje ordenado de cola y 10 reconexiones ≤ 30 000 ms; `QUEUE_DROP` explícito si se satura la cola.
- **Resultado obtenido:** **No verificado**.
- **Criterios de aceptación:** 10/10 reconexiones ≤ 30 s, 0 ejecuciones duplicadas de `activationId` y pérdidas en desborde declaradas explícitamente.
- **Método de medición:** reloj sincronizado / marcas seriales de recuperación de red hasta `requestShadow()` aplicado.
- **Evidencias:** log serial de corte/reconexión, exportación DynamoDB y CSV `reconnection`.
- **Estado:** **No verificado**.

### F06 — Estabilidad prolongada (≥ 30 min) y verificación de costo
- **Objetivo:** acreditar operación continua estable durante al menos 30 minutos y consumo real dentro de límites de capa gratuita.
- **Requerimientos:** RF1–RF18, RNF (estabilidad ≥ 30 min y costo).
- **Precondiciones:** montaje físico terminado, Free Tier verificado antes de la prueba, monitor serie grabando continuamente.
- **Datos de prueba:** operación normal durante ≥ 30 minutos con ciclos PIR, lecturas periódicas cada 60 s y cambios de nivel.
- **Procedimiento:** (1) Consultar consumo Free Tier previo (`GetFreeTierUsage`). (2) Mantener prototipo operando ≥ 30 min grabando serial completo. (3) Exportar datos de la misma ventana a DynamoDB y visualizarlos en el dashboard. (4) Consultar consumo posterior.
- **Resultado esperado:** ≥ 30 min continuos sin reinicios (`uptimeSeconds` monótono) ni bloqueos; registros completos visibles en reportes; consumo acorde a `estimate_usage.py`.
- **Resultado obtenido:** **No verificado**.
- **Criterios de aceptación:** duración real acreditada ≥ 30 min, 0 reinicios inesperados, datos visibles en dashboard y consumo dentro de capa gratuita.
- **Método de medición:** timestamps UTC de inicio/fin, `uptimeSeconds` en serial/DynamoDB y `GetFreeTierUsage`.
- **Evidencias:** serial continuo ≥ 30 min, exportación JSON de la sesión, capturas del dashboard y registro de consumo AWS.
- **Estado:** **No verificado**.

### F07 — Portal cautivo WiFiManager y reapertura USB (`WIFI`)
- **Objetivo:** validar configuración de red sin reprogramar, persistencia tras reinicio, manejo de errores de credenciales y continuidad Edge durante el portal.
- **Requerimientos:** RF16, RNF (`wifi_association ≤ 30 s`, `portal_operator ≤ 120 s`).
- **Precondiciones:** firmware real cargado; `portal_secrets.h` configurado privadamente; acceso serial 115200 baudios.
- **Datos de prueba:** arranque sin credenciales, SSID válido, contraseña errónea, red ausente y comando USB `WIFI`.
- **Procedimiento:** (1) Abrir portal por ausencia de red o enviando `WIFI`. (2) Ingresar contraseña incorrecta y comprobar permanencia del portal y continuidad del motor DC. (3) Ingresar red válida 10 veces midiendo `wifi_association` y `portal_operator`. (4) Reiniciar ESP32 verificando reconexión automática sin perder NVS ni certificados.
- **Resultado esperado:** 10 asociaciones ≤ 30 s, 10 configuraciones de operador ≤ 120 s, persistencia tras reinicio y reapertura sin reflashear.
- **Resultado obtenido:** compilación con `WiFiManager 2.0.17` verificada; **ejecución física en ESP32: No verificado**.
- **Criterios de aceptación:** 10/10 mediciones dentro de umbral, heap libre estable y conservación de NVS/certificados.
- **Método de medición:** marcas seriales (`PORTAL_OPEN`, `NETWORK_CONNECTED`) y cronometraje de flujo completo.
- **Evidencias:** video sanitizado (sin mostrar contraseñas), log serial con heap libre y CSV `wifi_association` / `portal_operator`.
- **Estado:** **No verificado**.

### F08 — Reportes implementados y actualidad de datos
- **Objetivo:** validar filtros por Thing y rango de fechas, cálculo de indicadores, manejo de errores/ventanas vacías y latencia de actualidad en pantalla.
- **Requerimientos:** RF17, RF18, RNF (`report_freshness ≤ 45 s`).
- **Precondiciones:** exportador corriendo contra datos físicos (`--refresh 30 --provenance physical --aws-free-tier-verified`) y servidor `serve_reports.py` abierto en navegador.
- **Datos de prueba:** sesión física real (F06) + 10 eventos nuevos generados en vivo.
- **Procedimiento:** (1) Probar filtro por Thing, filtro por fechas UTC−4, paginación y descarga JSON (`browserFirstSeen`). (2) Probar rango vacío y desconexión simulada de consulta verificando preservación del último snapshot. (3) Medir 10 veces desde primera visibilidad consistente en DynamoDB hasta aparición del `messageId` en pantalla.
- **Resultado esperado:** ambos reportes renderizan datos reales correctos; 10 medidas `report_freshness` ≤ 45 000 ms.
- **Resultado obtenido:** lógica de filtros, métricas y preservación de errores validada en `test_dashboard.mjs` (12 tests), `test_reports.py` y `test_export_cli.py`; **actualidad con datos físicos reales: No verificado**.
- **Criterios de aceptación:** 10/10 medidas ≤ 45 s, filtros/exportación exactos y capturas reales sin datos sintéticos.
- **Método de medición:** marca de primera visibilidad consistente en DynamoDB vs `browserFirstSeen` / observación en pantalla.
- **Evidencias:** capturas reales del dashboard, `snapshot.json` físico copiado a `evidencias/proyecto-final/` y CSV `report_freshness`.
- **Estado:** **No verificado**.

---

## 4. Herramientas de consolidación de mediciones

- **Formato CSV obligatorio** (`.local/mediciones.csv` y copia final en `evidencias/proyecto-final/mediciones.csv`):
  ```csv
  metric,condition,run,durationMs,physical,evidence
  ```
- **Métricas admitidas:** `voice_to_motor`, `storage_visibility`, `reconnection`, `pir_to_motor`, `level_to_rgb`, `wifi_association`, `portal_operator`, `report_freshness`.
- **Resumen estadístico reproducible:**
  ```powershell
  ./.venv/Scripts/python.exe -m scripts.analyze_measurements .local/mediciones.csv
  ```
  El analizador exige `physical=true`, referencia de evidencia y al menos 10 repeticiones únicas; si hay menos de 10 muestras válidas, emite automáticamente `"No verificado"`.
- **Cotejo de integridad por `messageId`:**
  ```powershell
  ./.venv/Scripts/python.exe -m scripts.analyze_evidence HISTORICO.json --serial SERIAL.txt
  ```
- **Indexado anti-duplicados (SHA-256):**
  ```powershell
  ./.venv/Scripts/python.exe -m scripts.index_evidence evidencias/proyecto-final | Out-File -Encoding utf8 .local/evidence-final-index.json
  ```
