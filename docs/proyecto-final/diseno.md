# Diseño del sistema — Proyecto Final

Vigente desde el 9 de diciembre de 2026: sustituye el servomotor histórico por un **motor DC RF-510-18280 (3 V nominal)** accionado mediante puente H **L298N** y regulador **LM2596**, e incorpora **WiFiManager 2.0.17** con reapertura por USB (`WIFI`) y reportes implementados con datos reales ([motor-dc.md](motor-dc.md), [conexiones-circuito.md](conexiones-circuito.md), [circuito.svg](circuito.svg)). Las evidencias anteriores del servomotor SG90 no validan este montaje.

---

## 1. Casos de uso del sistema

### 1.1 Diagrama de casos de uso

```mermaid
flowchart LR
  OL(["Operador local"])
  UA(["Usuario Alexa"])
  AD(["Administrador"])
  ESP(["Objeto Inteligente ESP32"])
  AWS(["AWS IoT Core / Lambda / DynamoDB"])

  CU01["CU01: Configurar WiFi en portal cautivo"]
  CU02["CU02: Vincular y desvincular dispositivo por código"]
  CU03["CU03: Consultar sensores, actuadores y configuración"]
  CU04["CU04: Activar dosificación por voz"]
  CU05["CU05: Dosificar automáticamente por PIR en Edge"]
  CU06["CU06: Indicar nivel puntual con LED RGB sin bloqueo"]
  CU07["CU07: Cambiar modo e intervalo automático"]
  CU08["CU08: Operar sin red y sincronizar al reconectar"]
  CU09["CU09: Validar y almacenar histórico idempotente"]
  CU10["CU10: Exportar y consultar reportes de decisión"]

  OL --> CU01
  OL --> CU10
  AD --> CU02
  UA --> CU02
  UA --> CU03
  UA --> CU04
  UA --> CU07
  ESP --> CU05
  ESP --> CU06
  ESP --> CU08
  ESP --> CU09
  AWS --> CU09
  AWS --> CU10
```

### 1.2 Especificación de casos de uso (CU01–CU10)

| ID | Nombre | Actor principal | Objetivo | Requerimientos | Implementación | Pruebas |
|---|---|---|---|---|---|---|
| **CU01** | Configurar red WiFi mediante portal cautivo | Operador local | Conectar el ESP32 a una red WiFi parametrizable y persistente sin reprogramar el firmware | RF16 | `NetworkManager.h`, `NetworkManager.cpp` | F07 |
| **CU02** | Vincular y desvincular dispositivo por código autorizado | Usuario Alexa / Administrador | Asociar de forma persistente un `userId` de Alexa con un `thingName` autorizado mediante permiso temporal | RF7, RF8, RF9 | `scripts/prepare_pairing.py`, `AmbientadorSkill::bind_code` (`backend/lambda_function.py`) | F02 |
| **CU03** | Consultar estado de sensores, actuadores y parámetros | Usuario Alexa | Obtener en lenguaje natural la última lectura válida de movimiento, nivel, LED, motor, modo o intervalo | RF4, RF6, RF14 | `AmbientadorSkill::handle` (`backend/lambda_function.py`) | F02 |
| **CU04** | Activar dosificación por comando de voz | Usuario Alexa | Solicitar un ciclo de dosificación a través de `desired.activationId` sin conflicto con ciclos activos | RF3, RF5 | `AmbientadorSkill::command`, `Ambientador::applyDesired` | F02, F03 |
| **CU05** | Dosificar automáticamente por detección PIR en el Edge | Objeto Inteligente ESP32 | Ejecutar un pulso de 500 ms y recuperación de 3000 ms ante un flanco ascendente PIR en modo automático | RF1, RF12, RF13 | `Ambientador::updateSensor`, `DcMotor` | F01, F03 |
| **CU06** | Supervisar nivel puntual de líquido e indicador RGB | Objeto Inteligente ESP32 | Mostrar verde con nivel suficiente y rojo con nivel bajo tras filtrado de 500 ms sin bloquear dosis | RF1, RF12, RF13 | `LevelIndicator::update` (`firmware/src/LevelIndicator.cpp`) | F01, F03 |
| **CU07** | Configurar modo automático e intervalo mínimo | Usuario Alexa | Cambiar y persistir en NVS el modo (`automatic`) y el intervalo (`cooldownSeconds` entre 5 y 86400 s) | RF3, RF14 | `AmbientadorSkill::command`, `Ambientador::applyDesired` | F02, F03 |
| **CU08** | Operar sin conexión y sincronizar al reconectar | Objeto Inteligente ESP32 | Mantener automatización Edge y cola RAM de 32 mensajes sin red; drenar telemetría y aplicar `desired` pendiente al volver | RF2, RF3, RF13 | `TelemetryQueue`, `Ambientador::connect`, `requestShadow` | F05 |
| **CU09** | Validar y almacenar histórico idempotente | AWS IoT Rule / Lambda | Filtrar reportes aceptados v4/v5, validar tipos/rangos/coherencia e insertar una sola vez por `(thingName, recordKey)` | RF10, RF11, RF12 | `infra/history-rule.sql`, `backend/storage_function.py` | F04 |
| **CU10** | Exportar y consultar reportes para toma de decisiones | Operador local / Usuario | Extraer datos reales mediante `Query` paginada de solo lectura y visualizar reposición, uso y calidad | RF17, RF18 | `reports/repository.py`, `reports/exporter.py`, `reports/web/` | F08 |

#### Detalle estructurado de flujos por caso de uso

1. **CU01 — Configurar red WiFi mediante portal cautivo (RF16)**
   - **Precondiciones:** Firmware real compilado con `portal_secrets.h` y cargado en el ESP32; sin credenciales guardadas o con acceso serial a 115200 baudios.
   - **Disparador:** Arranque sin SSID guardado, pérdida de red ≥ 30 s o recepción del comando `WIFI` por puerto USB.
   - **Flujo principal:** (1) `NetworkManager::run()` suspende los intentos MQTT activando `portal = true` y levanta el AP `Ambientador-XXXXXX` protegido con `PORTAL_PASSWORD`. (2) El operador se conecta al AP y abre `http://192.168.4.1`. (3) Ingresa SSID y contraseña de la red objetivo y guarda. (4) El ESP32 persiste credenciales en el SDK WiFi, cierra el AP, desactiva `portal` y sincroniza NTP antes de conectar MQTT TLS.
   - **Flujos alternativos:** Si se envía `WIFI\n` por serial estando conectado, `NetworkManager::tick()` activa `reopen` y abre el portal sin borrar certificados, vínculo, modo, intervalo ni `activationId`.
   - **Flujos de excepción:** Contraseña incorrecta o red ausente mantiene el portal abierto hasta 180 s y reintenta asociación tras 30 s; las reglas Edge (`DcMotor`, PIR y RGB) continúan funcionando sin bloqueo.
   - **Postcondiciones:** Credenciales persistidas entre reinicios; objeto listo para NTP y MQTT TLS.

2. **CU02 — Vincular y desvincular dispositivo por código autorizado (RF7–RF9)**
   - **Precondiciones:** Tabla `AmbientadorVinculaciones` existente; `ALLOW_LEGACY_BINDING=false`; Thing registrado en IoT Core y permitido por IAM.
   - **Disparador:** El administrador genera un código temporal (`prepare_pairing.py`) y el usuario pronuncia `vincula con el código {codigo}` o `desvincula mi ambientador`.
   - **Flujo principal:** (1) `Lambda` valida formato de 8 dígitos y consulta `pair#<sha256>` con `ConsistentRead=True`. (2) Verifica `authorizedUserId == userId`, vigencia `expiresAt > now` y formato de `thingName`. (3) Verifica existencia del Thing mediante `iot:DescribeThing`. (4) Guarda `{userId, thingName, fechaVinculacion}` en `AmbientadorVinculaciones` y confirma al usuario.
   - **Flujos alternativos:** Con `DesvincularIntent`, elimina únicamente el registro del `userId` solicitante sin alterar NVS ni otros usuarios.
   - **Flujos de excepción:** Código vencido, formato inválido, Thing inexistente o cuenta Alexa distinta de `authorizedUserId` rechazan la vinculación sin modificar la tabla.
   - **Postcondiciones:** Vínculo persistente por usuario en DynamoDB o eliminación limpia del vínculo.

3. **CU03 — Consultar estado de sensores, actuadores y configuración (RF4, RF6, RF14)**
   - **Precondiciones:** Usuario vinculado en DynamoDB y dispositivo con reportes recientes en el Shadow (`sampledAt` ≤ 180 s).
   - **Disparador:** Consulta de voz en Alexa (*hay movimiento*, *cuál es el nivel de fragancia*, *de qué color está el led*, *cuál es el estado del motor*, *cuál es el modo actual*, *cuál es el intervalo*).
   - **Flujo principal:** (1) `Lambda` resuelve `thingName` por `userId` y lee el Shadow (`GetThingShadow`). (2) Valida frescura de `sampledAt` (≤ 180 s y no futuro > 10 s). (3) Responde con el estado observado/aplicado en `reported` aclarando alcance puntual del nivel y ausencia de medición física de aerosol.
   - **Flujos alternativos:** Si `pirReady` es falso, informa que el PIR está en estabilización de 60 s.
   - **Flujos de excepción:** Usuario no vinculado solicita vinculación por código; datos antiguos (> 180 s) o `levelReady=false` devuelven aviso de falta de lectura reciente sin inventar estados.
   - **Postcondiciones:** Lectura consistente de `reported` sin modificar `desired`.

4. **CU04 — Activar dosificación por comando de voz (RF3, RF5)**
   - **Precondiciones:** Usuario vinculado; Shadow accesible; motor libre (`idle`).
   - **Disparador:** El usuario dice *activa el ambientador* (`ActivarIntent`).
   - **Flujo principal:** (1) `Lambda` lee el Shadow actual, comprueba ausencia de `activationId` pendiente y que `motorState` no esté en `powered`/`recovering`. (2) Ejecuta `UpdateThingShadow` con `version` escribiendo solo `desired.activationId = requestId`. (3) El ESP32 recibe `delta` (o `get/accepted`), persiste `activationId` en NVS antes de accionar, ejecuta pulso `powered` (500 ms) → `recovering` (3000 ms) → `idle` con origen `voz` y publica `reported`.
   - **Flujos alternativos:** Si el motor está en reposo, una orden por voz puede omitir la espera del intervalo automático `cooldownSeconds`, pero nunca la recuperación de 3000 ms.
   - **Flujos de excepción:** Conflicto de versión (`ConflictException`) reintenta lectura/escritura hasta 3 veces; motor ocupado o activación pendiente rechazan la nueva orden con mensaje explicativo.
   - **Postcondiciones:** `reported.activationId` converge con `desired.activationId` y se registran tres transiciones con `origin="voz"`.

5. **CU05 — Dosificar automáticamente por detección PIR en el Edge (RF1, RF12, RF13)**
   - **Precondiciones:** `pirReady == true` (transcurridos 60 s de estabilización), `automatic == true`, `phase == "idle"`, intervalo `cooldownSeconds` cumplido.
   - **Disparador:** Flanco ascendente `LOW → HIGH` en `GPIO27` (HC-SR501).
   - **Flujo principal:** (1) `Ambientador::updateSensor()` detecta transición `false → true`. (2) Llama a `startCycle(now, "edge")`, habilitando `ENA` (GPIO18), `IN1=HIGH`, `IN2=LOW`. (3) A los 500 ms `DcMotor::update()` apaga `ENA` pasando a `recovering` e incrementando `cyclesSinceBoot`. (4) A los 3000 ms de recuperación pasa a `idle` y consulta Shadow si hay MQTT conectado.
   - **Flujos alternativos:** Un nivel bajo (`lowLevel == true`) no bloquea este flujo.
   - **Flujos de excepción:** PIR sostenido en `HIGH` no dispara ciclos repetidos; flancos durante `powered` o `recovering` no se encolan.
   - **Postcondiciones:** Tres eventos `motor` (`idle→powered`, `powered→recovering`, `recovering→idle`) encolados con origen `edge`.

6. **CU06 — Supervisar nivel puntual de líquido e indicador RGB sin bloqueo (RF1, RF12, RF13)**
   - **Precondiciones:** Sensor XKC-Y23A-NPN en recipiente no metálico conectado a `GPIO26` con `INPUT_PULLUP` y LED RGB cátodo común con resistencias de 220 Ω en `GPIO21/22/23`.
   - **Disparador:** Cambio estable durante 500 ms en `GPIO26`.
   - **Flujo principal:** (1) `LevelIndicator::update()` filtra rebotes durante `kStableMs = 500 ms`. (2) Con señal `LOW` (líquido detectado) enciende PWM verde; con `HIGH` (nivel bajo) enciende PWM rojo. (3) `Ambientador::tick()` encola evento `rgb` (`off→green`, `off→red`, `green→red` o `red→green`) con `origin="edge"`.
   - **Flujos alternativos:** Al iniciar, el RGB permanece `off` hasta completar la primera ventana estable de 500 ms.
   - **Flujos de excepción:** Un cable abierto en colector NPN puede leerse como `HIGH` (nivel bajo) sin impedir las dosis.
   - **Postcondiciones:** Estado visual local actualizado y evento registrado en cola.

7. **CU07 — Configurar modo automático e intervalo mínimo desde Alexa (RF3, RF14)**
   - **Precondiciones:** Usuario vinculado; rango válido `5 <= cooldownSeconds <= 86400`.
   - **Disparador:** *Activa/desactiva el modo automático* o *cambia el intervalo a {segundos} segundos*.
   - **Flujo principal:** (1) `Lambda` valida entero en `[5, 86400]` y escribe `desired.automatic` o `desired.cooldownSeconds` con control de versión. (2) El ESP32 recibe `delta`, persiste en NVS (`preferences.putBool` / `putUInt`), actualiza su estado aplicado y reporta en `reported`.
   - **Flujos alternativos:** Desactivar modo automático mientras hay un pulso en curso permite finalizar ese ciclo sin interrumpirlo e impide nuevos disparos por PIR.
   - **Flujos de excepción:** Valores fuera de rango (`<5` o `>86400`) son rechazados por Lambda antes de tocar el Shadow y también ignorados por el firmware si llegaran vía `desired`.
   - **Postcondiciones:** Configuración persistente ante reinicios y consultable desde `reported`.

8. **CU08 — Operar sin conexión y sincronizar al reconectar (RF2, RF3, RF13)**
   - **Precondiciones:** Configuración persistida en NVS; pérdida de WiFi o corte temporal de AWS IoT Core.
   - **Disparador:** Caída de enlace WiFi o fallo TLS/MQTT.
   - **Flujo principal:** (1) El ESP32 continúa evaluando PIR, `DcMotor` y `LevelIndicator` en el Edge. (2) `TelemetryQueue` almacena hasta 32 mensajes JSON en RAM preservando `observedAtMs`, `publishedAtMs` y `messageId`. (3) Al restablecer WiFi y NTP, `Ambientador::connect()` suscribe tópicos Shadow y ejecuta `requestShadow()` (`/get`) antes de drenar la cola. (4) Aplica `desired` pendiente (una sola vez gracias a `lastActivation` en NVS) y publica en orden los mensajes pendientes esperando `clientToken` en `/update/accepted`.
   - **Flujos alternativos:** Si no hay reloj NTP al arranque, marca `observedAtMs=0` (`clockKnown=false`).
   - **Flujos de excepción:** Si la cola supera 32 mensajes, descarta los nuevos manteniendo la cabeza e incrementa `droppedRecords`; un reinicio físico borra la cola RAM pendiente.
   - **Postcondiciones:** Convergencia de Shadow y drenaje ordenado de telemetría acumulada.

9. **CU09 — Validar y almacenar histórico idempotente en DynamoDB (RF10, RF11, RF12)**
   - **Precondiciones:** Regla IoT `ambientador_p4_history` habilitada; tabla `HistoryTable` con PK `thingName`, SK `recordKey` y TTL `expiresAt`.
   - **Disparador:** Mensaje aceptado en `$aws/things/+/shadow/update/accepted` con `schemaVersion` 4 o 5 y `clientToken == state.reported.messageId`.
   - **Flujo principal:** (1) La regla IoT proyecta `reported`, `topic(3) AS thingName` y `timestamp() AS receivedAtMs` e invoca `StorageFunction`. (2) `validate_record()` verifica tipos estrictos (rechaza `bool` como `int`), rangos, coherencia de `ledColor`, `motorState`/`motorEnabled` y transiciones válidas. (3) Enriquece con `recordKey = "{observedAtMs:013d}#{messageId}"`, `clockKnown`, `storedAtMs`, `storageLatencyMs` y `expiresAt` (+7 días). (4) Ejecuta `put_item` con `ConditionExpression="attribute_not_exists(recordKey)"`.
   - **Flujos alternativos:** Reintentos del mismo `messageId` reciben `ConditionalCheckFailedException` y retornan `duplicate` sin duplicar filas.
   - **Flujos de excepción:** Registros malformados retornan `discarded`; errores transitorios de DynamoDB se propagan para activar los reintentos asíncronos de Lambda.
   - **Postcondiciones:** Histórico íntegro, validado y deduplicado.

10. **CU10 — Exportar histórico y consultar reportes para toma de decisiones (RF17, RF18)**
    - **Precondiciones:** Identidad IAM de solo lectura (`dynamodb:Query` limitado a Things autorizados) o archivo JSON exportado; elegibilidad/consumo AWS verificados previamente.
    - **Disparador:** Ejecución de `scripts/export_reports.py` (única o periódica cada 30 s) y apertura de `http://127.0.0.1:8765` (`serve_reports.py`).
    - **Flujo principal:** (1) `repository.py` ejecuta `Query` paginada por PK exacta y SK en `[inicioMs#, finMs#~]` más prefijo `0000000000000#`, recorriendo todos los `LastEvaluatedKey` bajo topes de 100 páginas / 5000 filas / 20 RCU / 25 s y máximo 1 RCU/s. (2) `exporter.py` revalida registros, excluye TTL vencido, deduplica por `(thingName, messageId)` y reemplaza atómicamente `snapshot.json` y `status.json`. (3) El navegador recarga cada 5 s, filtra por Thing y rango de fechas (UTC−4) y presenta Reposición (nivel puntual, antigüedad, descensos y cronología), Operación (pulsos `powered→recovering` por origen `edge`/`voz`, barras horarias y configuración aplicada) y Calidad.
    - **Flujos alternativos:** Descarga local de JSON filtrado con marca `browserFirstSeen` para auditoría de actualidad.
    - **Flujos de excepción:** Si se excede un límite o falla DynamoDB, `status.json` reporta error y la UI conserva el último snapshot válido sin mostrar «cero ciclos».
    - **Postcondiciones:** Información trazable y segura sin exponer credenciales en el navegador.

---

## 2. Diagramas de bloques y arquitectura del sistema

### 2.1 Diagrama de bloques del objeto inteligente

```mermaid
flowchart LR
  PIR["PIR HC-SR501 (GPIO27)"] --> ESP["ESP32 DOIT DEVKIT V1 - Ambientador"]
  XKC["Nivel XKC-Y23A-NPN (GPIO26, INPUT_PULLUP)"] --> FIL["LevelIndicator (filtro 500 ms)"]
  FIL --> ESP
  FIL --> RGB["LED RGB cátodo común (GPIO21/22/23, 220 ohm/canal)"]
  ESP --> MOT["DcMotor (GPIO18 ENA, GPIO19 IN1, GPIO25 IN2)"]
  MOT --> L298["Puente H L298N (Canal A)"]
  ADP["Adaptador 9 V DC"] --> LM["Regulador LM2596"]
  LM --> L298
  L298 --> DC["Motor DC RF-510-18280 (3 V)"]
  NVS[("Memoria NVS (modo, intervalo, activationId)")] <--> ESP
  USB["Puerto USB (5 V lógica ESP32 y comando WIFI)"] <--> NET["NetworkManager (tarea núcleo 0 / WiFiManager 2.0.17)"]
  NET <--> ESP
  ESP --> COLA["TelemetryQueue (cola RAM 32 mensajes)"]
  COLA --> TLS["MQTT sobre TLS (puerto 8883)"]
```

### 2.2 Diagrama de arquitectura general del sistema

```mermaid
flowchart LR
  OL(["Operador local"]) -- "Configura SSID/clave o envía WIFI por USB" --> PORTAL["Portal cautivo WiFiManager 2.0.17"]
  PORTAL --> ESP["Objeto Inteligente ESP32 (Control Edge + DcMotor)"]
  UA(["Usuario Alexa"]) -- "Voz / texto (es-ES)" --> AX["Skill de Alexa (Simulador Test)"]
  AX -- "Intent + slots + userId" --> LA["AWS Lambda Backend Alexa (lambda_function.py)"]
  LA <--> DBV[("DynamoDB AmbientadorVinculaciones")]
  LA -- "GetThingShadow / UpdateThingShadow (solo desired)" --> SH[("AWS IoT Core: Device Shadow clásico")]
  ESP -- "Publica reported + clientToken (MQTT TLS)" --> SH
  SH -- "Entrega delta / get accepted" --> ESP
  SH -- "update/accepted (schemaVersion 4 o 5 y clientToken = messageId)" --> R{{"IoT Rule: ambientador_p4_history"}}
  R -- "Invocación asíncrona" --> LS["AWS Lambda Almacenamiento (storage_function.py)"]
  LS -- "PutItem condicional + TTL 7 días" --> DBH[("DynamoDB HistoryTable")]
  DBH -- "Query paginada de solo lectura (1 RCU/s max)" --> EXP["Exportador Python local (export_reports.py)"]
  EXP -- "Escritura atómica snapshot.json / status.json" --> SRV["Servidor local HTTP solo lectura (serve_reports.py)"]
  SRV --> UI["Dashboard web local (Reposición, Operación y Calidad)"]
  OL -- "Filtra por Thing y fechas; decide reposición o intervalo" --> UI
```

---

## 3. Circuito eléctrico actualizado

El esquema completo actualizado para el Proyecto Final (motor DC, L298N, LM2596, RGB con resistencias de 220 Ω por canal, HC-SR501 y XKC-Y23A-NPN) se encuentra en [circuito.svg](circuito.svg), complementado por el detalle borne a borne y la secuencia de energización segura de [conexiones-circuito.md](conexiones-circuito.md) y [motor-dc.md](motor-dc.md).

---

## 4. Diagramas de clases y componentes

### 4.1 Diagrama de clases del firmware (ESP32)

```mermaid
classDiagram
  class Ambientador {
    -WiFiClientSecure tls
    -PubSubClient mqtt
    -DcMotor motor
    -Preferences preferences
    -LevelIndicator level
    -TelemetryQueue telemetry
    -NetworkManager network
    -bool automatic
    -uint32_t cooldownSeconds
    -String lastActivation
    -String phase
    -uint32_t cycles
    +begin() void
    +tick() void
    -connect(now) void
    -requestShadow() void
    -onMessage(name, payload, length) void
    -applyDesired(desired) void
    -updateSensor(now) void
    -startCycle(now, origin) void
    -updateMotor() void
    -report(now) void
    -capture(actuator, from, to, origin) void
  }

  class DcMotor {
    +kPulseMs = 500
    +kRecoveryMs = 3000
    -Phase phase_
    -uint32_t started_
    +begin() void
    +start() bool
    +update() bool
    +state() char_ptr
    +enabled() bool
  }

  class LevelIndicator {
    -bool raw_
    -bool low_
    -bool ready_
    -uint32_t changedAt_
    +begin() void
    +update(now) bool
    +ready() bool
    +low() bool
    +color() char_ptr
  }

  class TelemetryQueue {
    -array~String,32~ pending_
    -String bootId_
    -String inFlight_
    -uint32_t sequence_
    -uint32_t dropped_
    +begin() void
    +push(reported) void
    +publish(mqtt, topic, now) void
    +acknowledge(token) void
    +dropped() uint32_t
    +epochMs()$ uint64
  }

  class NetworkManager {
    -WiFiManager manager
    -atomic~bool~ reopen
    -atomic~bool~ portal
    -TaskHandle_t task
    +begin() bool
    +tick() void
    +ready() bool
    -runTask(context)$ void
    -run() void
  }

  Ambientador *-- DcMotor
  Ambientador *-- LevelIndicator
  Ambientador *-- TelemetryQueue
  Ambientador *-- NetworkManager
  NetworkManager *-- WiFiManager
```

WiFiManager vive en una tarea de red de 8192 bytes de pila, núcleo 0, prioridad 1. Esa tarea es su único propietario y usa `process()` en modo portal no bloqueante. La asociación que internamente puede esperar se mantiene fuera del loop de actuadores. `tick()` solo procesa hasta 32 caracteres USB por vuelta y comunica la solicitud mediante un booleano atómico. Un segundo booleano suspende MQTT durante el portal. No se intercambian datos de sensores entre tareas.

La lógica de motor DC no usa esperas bloqueantes; se retiró `delay(5)` del loop. El cliente MQTT sigue siendo propiedad exclusiva de `Ambientador`, con conexiones TLS solo en `idle`. Esas conexiones síncronas pueden retrasar la detección de un nuevo flanco PIR: se debe medir antes de certificar el límite de 100 ms bajo fallos de AWS. El procesamiento del portal no constituye garantía de tiempo real ni de memoria dinámica suficiente: ambos deben medirse en placa.

### 4.2 Diagrama de componentes de Backend AWS y Subsistema de Reportes

```mermaid
classDiagram
  class AmbientadorSkill {
    +table
    +iot
    +shadow
    +skill_id
    +allow_legacy_binding
    +bind_code(user_id, value)
    +get_shadow(thing)
    +command(thing, request_id, automatic, cooldown_seconds)
    +handle(event)
    +respond(text, end)$
  }

  class StorageModule {
    <<module storage_function.py>>
    +integer(value, minimum, maximum)$
    +validate_record(event, stored_at_ms)$
    +store_record(event, table, now_ms)$
    +lambda_handler(event, context)$
  }

  class ReportsRepository {
    <<module reports/repository.py>>
    +Limits
    +query_window(table, things, start_ms, end_ms, limits)$
  }

  class ReportsExporter {
    <<module reports/exporter.py>>
    +validate_window(things, start_ms, end_ms)$
    +load_rows(path)$
    +snapshot(rows, things, start_ms, end_ms, now_ms, provenance, query_info)$
    +atomic_json(path, document)$
  }

  class DashboardWeb {
    <<modules app.js / metrics.mjs>>
    +validateSnapshot(data)
    +summarize(data, thing, start, end, now)
    +drawTimeline()
    +drawChart()
  }

  AmbientadorSkill --> DynamoDB_Vinculaciones : Get/Put/DeleteItem
  AmbientadorSkill --> AWS_IoT_Core : DescribeThing / Shadow
  StorageModule --> DynamoDB_History : PutItem condicional
  ReportsRepository --> DynamoDB_History : Query paginada solo lectura
  ReportsExporter --> ReportsRepository : consume filas
  DashboardWeb --> ReportsExporter : lee snapshot.json y status.json
```

---

## 5. Diagramas de estados

### 5.1 Estados de arranque, conectividad y portal WiFi (`NetworkManager`)

```mermaid
stateDiagram-v2
  [*] --> Asociacion
  Asociacion --> Portal: Sin credenciales o 30 s sin red
  Asociacion --> Conectado: Red guardada válida
  Conectado --> Portal: Comando USB WIFI
  Conectado --> Asociacion: Red perdida
  Portal --> Asociacion: Credenciales guardadas o cierre (180 s)
  Portal --> Portal: Contraseña errónea mientras portal abierto
```

Durante portal y desconexión se conservan PIR, motor DC, nivel/RGB y cola RAM limitada a 32 registros. El nivel bajo nunca impide dosis. Tras recuperar WiFi se sincroniza reloj NTP, conecta MQTT TLS y solicita `desired` pendiente, conservando deduplicación por `activationId`.

### 5.2 Estados ortogonales de control Edge (`Ambientador`, `DcMotor`, `LevelIndicator`)

```mermaid
stateDiagram-v2
  state Modo {
    [*] --> RecuperadoNVS
    RecuperadoNVS --> Manual: automatic=false por defecto
    RecuperadoNVS --> Automatico: automatic=true persistido
    Manual --> Automatico: desired.automatic=true
    Automatico --> Manual: desired.automatic=false
  }
  state MotorDC {
    [*] --> recovering: Arranque o reset, ENA=LOW
    recovering --> idle: Transcurren al menos 3000 ms
    idle --> powered: Voz válida o flanco PIR elegible (ENA=HIGH)
    powered --> recovering: 500 ms diseño, ENA=LOW, contar pulso
  }
  state IndicadorRGB {
    [*] --> off: Arranque antes de 500 ms
    off --> green: Primera lectura estable con líquido
    off --> red: Primera lectura estable sin líquido
    green --> red: Nivel bajo estable 500 ms
    red --> green: Nivel suficiente estable 500 ms
  }
```

---

## 6. Diagramas de secuencia

### 6.1 Consulta de sensores y estado por voz

```mermaid
sequenceDiagram
  participant ESP as ESP32
  participant SH as Device Shadow
  actor U as Usuario Alexa
  participant AX as Alexa Simulator
  participant L as Lambda Alexa
  participant V as DynamoDB Vinculaciones
  ESP->>ESP: Lee PIR y XKC (con filtro 500 ms)
  ESP->>SH: Publica reported + sampledAt
  U->>AX: Pregunta estado (nivel, LED, PIR, motor, modo o intervalo)
  AX->>L: IntentRequest + userId
  L->>V: GetItem consistente(userId)
  V-->>L: thingName
  L->>SH: GetThingShadow(thingName)
  SH-->>L: state.reported
  L->>L: Verifica frescura (<= 180 s) y validez de campos
  L-->>AX: Respuesta en español con alcance puntual/aplicado
  AX-->>U: Respuesta hablada/escrita
```

### 6.2 Comando de voz sobre el motor DC

```mermaid
sequenceDiagram
  actor U as Usuario Alexa
  participant AX as Alexa Simulator
  participant L as Lambda Alexa
  participant V as DynamoDB Vinculaciones
  participant SH as Device Shadow
  participant ESP as ESP32 (Ambientador)
  participant M as DcMotor / L298N
  U->>AX: "Activa el ambientador"
  AX->>L: ActivarIntent + requestId + userId
  L->>V: GetItem consistente(userId)
  V-->>L: thingName
  L->>SH: GetThingShadow (verifica orden pendiente y motor libre)
  L->>SH: UpdateThingShadow (desired.activationId con version)
  SH-->>ESP: delta (o /get/accepted al reconectar)
  L-->>AX: "Envié la activación al ambientador..."
  AX-->>U: Confirmación de solicitud enviada
  ESP->>ESP: Valida activationId nuevo y guarda en NVS
  ESP->>M: start() -> IN1=HIGH, IN2=LOW, ENA=HIGH
  ESP->>ESP: capture("motor", "idle", "powered", "voz")
  Note over ESP,M: Transcurren 500 ms (valor inicial de diseño, sin delay)
  ESP->>M: update() -> ENA=LOW (salida libre), ++cycles
  ESP->>ESP: capture("motor", "powered", "recovering", "voz")
  Note over ESP,M: Recuperación mínima de 3000 ms con ENA=LOW
  ESP->>M: update() -> state="idle"
  ESP->>ESP: capture("motor", "recovering", "idle", "voz")
  ESP->>SH: Publica cola reported + clientToken (cuando phase=="idle")
```

### 6.3 Regla automática PIR en el Edge y aviso RGB sin bloqueo

```mermaid
sequenceDiagram
  participant PIR as HC-SR501 (GPIO27)
  participant XKC as XKC-Y23A-NPN (GPIO26)
  participant ESP as Ambientador / LevelIndicator
  participant M as DcMotor / L298N
  participant RGB as LED RGB (220 ohm)
  participant Q as TelemetryQueue
  XKC->>ESP: Cambio estable durante 500 ms
  alt Sin líquido a la altura del sensor
    ESP->>RGB: PWM rojo=255, verde=0, azul=0
  else Con líquido
    ESP->>RGB: PWM rojo=0, verde=255, azul=0
  end
  ESP->>Q: Evento rgb (origin="edge")
  PIR->>ESP: Flanco LOW -> HIGH tras 60 s de estabilización
  ESP->>ESP: Verifica automatic && idle && cooldownSeconds vencido (sin bloquear por nivel bajo)
  ESP->>M: start() -> pulso 500 ms y recuperación 3000 ms
  ESP->>Q: Tres eventos motor (origin="edge")
```

### 6.4 Vinculación por código autorizado (`VincularCodigoIntent`)

```mermaid
sequenceDiagram
  actor U as Usuario autorizado
  participant A as Alexa
  participant L as Lambda skill
  participant V as Tabla vinculaciones
  participant I as IoT Core
  U->>A: "Vincula con el código 12345678"
  A->>L: codigo + context.System.user.userId
  L->>V: GetItem consistente(pair#sha256)
  V-->>L: thingName, authorizedUserId, expiresAt
  L->>L: Valida formato, cuenta autorizada y vigencia
  L->>I: DescribeThing autorizado
  L->>V: PutItem del vínculo por userId real
  L-->>A: Confirma vinculación
```

### 6.5 Almacenamiento idempotente y flujo de reportes (RF17–RF18)

```mermaid
sequenceDiagram
  participant ESP as ESP32 (Cola RAM)
  participant SH as Device Shadow + IoT Rule
  participant LS as Lambda Almacenamiento
  participant DB as DynamoDB HistoryTable
  participant EXP as Exportador Python
  participant WEB as Dashboard Local
  ESP->>SH: update reported (messageId = clientToken)
  SH-->>ESP: /update/accepted (ACK de Shadow, no de DynamoDB)
  SH->>LS: IoT Rule dispara almacenamiento (schemaVersion 4 o 5)
  LS->>LS: validate_record() (tipos, rangos y coherencia)
  LS->>DB: PutItem condicional (attribute_not_exists(recordKey))
  EXP->>DB: Query por Thing e intervalo (todas las páginas, <= 1 RCU/s)
  DB-->>EXP: Filas y LastEvaluatedKey + ConsumedCapacity
  EXP->>EXP: Valida, excluye TTL, deduplica y escribe JSON atómico
  WEB->>EXP: Lee snapshot.json / status.json cada 5 s
  WEB->>WEB: Filtra por Thing/fechas y renderiza indicadores
```

---

## 7. Modelo de datos en DynamoDB y patrones de acceso

```mermaid
erDiagram
  AmbientadorVinculaciones {
    string userId PK "userId de Alexa o pair#<sha256>"
    string thingName "Nombre del Thing autorizado"
    string fechaVinculacion "Timestamp ISO-8601 UTC"
    string authorizedUserId "Solo en registros pair#"
    number expiresAt "Solo en registros pair# (Unix s)"
  }
  HistoryTable {
    string thingName PK "Nombre del Thing"
    string recordKey SK "<observedAtMs_13d>#<messageId>"
    string messageId "p4-<24hex>-<seq>"
    number schemaVersion "4 (servo) o 5 (motor DC)"
    number observedAtMs "0 si reloj desconocido"
    number sampledAt "Segundos Unix"
    number publishedAtMs "Primer intento de envío"
    number receivedAtMs "Timestamp de IoT Rule"
    number storedAtMs "Instante previo a PutItem"
    number storageLatencyMs "storedAtMs - publishedAtMs"
    boolean clockKnown "true si observedAtMs != 0"
    boolean presence "Lectura PIR"
    boolean pirReady "Estabilización 60 s"
    boolean automatic "Modo automático aplicado"
    number cooldownSeconds "Intervalo aplicado (5..86400)"
    boolean levelReady "Filtro 500 ms completo"
    boolean lowLevel "Nivel bajo puntual"
    string ledColor "off | green | red"
    string motorState "idle | powered | recovering (v5)"
    boolean motorEnabled "Orden ENA aplicada (v5)"
    number motorPulseMs "Duración configurada del pulso"
    number motorRecoveryMs "Espera mínima de recuperación"
    number cyclesSinceBoot "Pulsos finalizados en arranque"
    number uptimeSeconds "Segundos desde arranque"
    number droppedRecords "Descartes acumulados de cola"
    string recordKind "reading | event"
    map event "actuator, from, to, origin (opcional)"
    number expiresAt "TTL Unix segundos (+7 días)"
  }
```

Los contratos Shadow, reglas y circuito están detallados en [contratos.md](contratos.md), y los indicadores calculados por cada reporte junto con sus decisiones en [reportes.md](reportes.md). No se realiza control automático en nube adicional porque el caso de uso requiere respuesta local inmediata y operación autónoma ante cortes de Internet; las decisiones sobre tendencias históricas orientan al usuario desde los reportes implementados.
