# Informe Técnico — Proyecto Final
# Sistema IoT de Ambientador Inteligente con Portal Cautivo, AWS, Alexa y Reportes para Toma de Decisiones

| Identificación | Información |
|---|---|
| Universidad | Universidad Católica Boliviana — Sede Cochabamba |
| Carrera | Ingeniería de Sistemas |
| Asignatura | Internet de las Cosas — SIS-234 |
| Grupo | N2 |
| Integrantes | Jose Franz Corrales Agreda; Rasshid Lopez Mejia; Alejandro Bustamante Del Castillo |
| Gestión | 2026 |
| Fecha límite de entrega | Jueves 10 de diciembre de 2026, 17:45 |
| Repositorio | [Practica-4-IOT](https://github.com/JoseCorralesAgreda/Practica-4-IOT) |

> **Estado del informe:** Informe técnico final revisado (10 de diciembre de 2026); cierre editorial humano final pendiente (O04). Contiene las nueve secciones exigidas por [Proyecto_final.md](../../Proyecto_final.md) (§3.2). Incorpora observaciones funcionales directas del operador sobre el prototipo físico (10 dic 2026); la evidencia documental (capturas, serial, exportaciones) está **pendiente** de adjuntar y no sustituye mediciones experimentales. Permanecen **No verificados**: mediciones repetidas (≥10) y estabilidad ≥30 min, integridad por `messageId`, persistencia WiFi tras reinicio, despliegue efectivo v5, vinculación Alexa efectiva/integración completa y segunda cuenta. Los informes históricos de [Práctica 3](../informe.md) y [Práctica 4](../practica4/informe.md) se conservan intactos.

---

## Contenido

1. [Caso de Uso y Requerimientos](#1-caso-de-uso-y-requerimientos)
2. [Análisis y Diseño](#2-análisis-y-diseño)
3. [Desarrollo e Implementación](#3-desarrollo-e-implementación)
4. [Pruebas y Validaciones](#4-pruebas-y-validaciones)
5. [Resultados](#5-resultados)
6. [Atención de observaciones de la Práctica 4](#6-atención-de-observaciones-de-la-práctica-4)
7. [Conclusiones](#7-conclusiones)
8. [Recomendaciones](#8-recomendaciones)
9. [Anexos](#9-anexos)

---

## 1. Caso de Uso y Requerimientos

### 1.1 Descripción del problema, justificación y ampliación respecto a la Práctica 4

La aromatización convencional de espacios interiores exige accionamiento manual en cada ciclo y verificación visual periódica del recipiente para detectar el agotamiento del líquido. El sistema implementado resuelve ambos problemas integrando un objeto inteligente basado en **ESP32 DOIT DEVKIT V1**, un sensor de presencia **PIR HC-SR501**, un sensor capacitivo de nivel puntual **XKC-Y23A-NPN**, un indicador visual **LED RGB de cátodo común** y un actuador mecánico accionado por un **motor DC RF-510-18280 (3 V nominal)** mediante puente H **L298N** y regulador reductor **LM2596**, alimentados desde un adaptador de **9 V DC** (todas las cargas permanecen ≤ 12 V DC).

**Justificación de sensores y actuadores:**
- **1 sensor PIR HC-SR501 (`GPIO27`):** detecta cambios de movimiento en el ambiente para habilitar dosificaciones automáticas por flanco ascendente sin repetir activaciones por presencia sostenida.
- **1 sensor de nivel puntual XKC-Y23A-NPN (`GPIO26` con `INPUT_PULLUP`):** detecta presencia de líquido a la altura crítica del recipiente no metálico sin contacto directo con la fragancia. No se incorpora sensor ultrasónico porque la aplicación no requiere medir distancia ni porcentaje continuo de volumen.
- **1 actuador mecánico no LED — Motor DC RF-510-18280 vía L298N (`GPIO18/19/25`):** sustituye al servomotor SG90 de las Prácticas 3 y 4 por decisión del equipo del 9 de diciembre para accionar el mecanismo atomizador con un pulso inicial de diseño de `500 ms` y una recuperación libre mínima de `3000 ms` (retorno mecánico propio del atomizador). El motor opera a 3 V nominales; el límite general de cargas de hasta 12 V DC de la rúbrica se cumple con margen (alimentación 9 V → LM2596 → Vs ≤ 12 V DC).
- **1 LED RGB de cátodo común (`GPIO21/22/23`, resistencias de 220 Ω por color):** comunica localmente verde con nivel suficiente y rojo con nivel bajo, cumpliendo la regla de aviso sin bloqueo sobre las dosificaciones automáticas ni por voz.

**Ampliación respecto de la Práctica 4:**

| Aspecto | Base heredada (Práctica 4) | Ampliación del Proyecto Final |
|---|---|---|
| **Conectividad WiFi** | Credenciales compiladas en `secrets.h` (`WiFi.begin`) | Portal cautivo no bloqueante con **WiFiManager 2.0.17** en tarea dedicada (`NetworkManager`), persistencia de red y reapertura por comando serial `WIFI` (115200 baudios) sin reprogramar |
| **Actuador del atomizador** | Servomotor SG90 PWM (`servoState`, `servoAngle`, `schemaVersion=4`) | Motor DC 3 V mediante puente H L298N + LM2596 (`DcMotor`, `motorState`, `motorEnabled`, `motorPulseMs`, `motorRecoveryMs`, `schemaVersion=5` con compatibilidad histórica v4) |
| **Vinculación Alexa** | `VincularIntent` con nombre de Thing en slot | Vinculación por código temporal de 8 dígitos autorizado por cuenta (`VincularCodigoIntent`, `pair#<sha256>`), con `ALLOW_LEGACY_BINDING=false` por defecto |
| **Reportes y analítica** | Mockups estáticos ([reportes.html](../practica4/reportes.html), RF15) | Subsistema implementado (`reports/repository.py`, `reports/exporter.py`, `scripts/export_reports.py`, `scripts/serve_reports.py`, `reports/web/`): flujo `Query` paginado de solo lectura y dashboard web local con filtros por Thing y fechas (RF17–RF18) |
| **Observaciones docentes** | Informe evaluado en `a48fdb9` | Matriz de trazabilidad y cierre RF19 ([observaciones.md](observaciones.md)) más herramientas de integridad por ID (`analyze_evidence.py`), visibilidad real (`observe_storage.py`), estadísticas de ≥10 muestras (`analyze_measurements.py`) e índice SHA-256 (`index_evidence.py`) |

No se añade un segundo objeto físico ni un ultrasónico porque un único nodo ESP32 con PIR, XKC-Y23A-NPN, RGB y motor DC resuelve íntegramente el caso de uso planteado.

### 1.2 Objetivos, alcance y actores

**Objetivo general:** diseñar, implementar e integrar un sistema IoT completo para un ambientador inteligente configurable mediante portal cautivo, controlado por lógica Edge y comandos de Alexa a través del Device Shadow de AWS IoT Core, con almacenamiento histórico validado en DynamoDB y reportes implementados para la toma de decisiones.

**Objetivos específicos:**
1. Parametrizar la conexión WiFi mediante portal cautivo persistente y reapertura local sin reprogramar el dispositivo (RF16).
2. Integrar sensores PIR y XKC-Y23A-NPN junto con indicador RGB y motor DC mediante L298N con temporización no bloqueante y aviso de nivel bajo sin bloqueo (RF1, RF12, RF13).
3. Soportar interacción multiusuario en Alexa exclusivamente a través del Device Shadow y vinculación por código autorizado (RF3–RF9, RF14).
4. Procesar, validar e indexar telemetría y eventos v4/v5 en DynamoDB de forma idempotente mediante AWS IoT Rules y Lambda (RF2, RF10–RF12).
5. Implementar un flujo automatizado de solo lectura desde DynamoDB hasta reportes web locales orientados a la toma de decisiones (RF17–RF18).
6. Validar el sistema completo con pruebas automatizadas y ensayos físicos repetidos (≥10 muestras, integridad por ID y estabilidad ≥30 min), atendiendo las observaciones de la Práctica 4 (RF19).

**Actores:**
- **Operador local:** configura red WiFi por portal cautivo (`Ambientador-XXXXXX`), envía comando `WIFI` por USB y consulta el dashboard de reportes.
- **Usuario de Alexa:** vincula su cuenta mediante código, consulta sensores/actuadores/parámetros y envía órdenes por voz en `es-ES`.
- **Administrador del sistema:** aprovisiona Thing/certificados, genera códigos de vinculación (`prepare_pairing.py`), supervisa permisos IAM y verifica consumo en AWS.
- **Objeto Inteligente (ESP32):** ejecuta lectura de sensores, control Edge del motor DC e indicador RGB, cola RAM y comunicación MQTT TLS.
- **Servicios AWS (IoT Core, Lambda, DynamoDB):** mantienen Shadow clásico, vinculaciones, reglas IoT e histórico con TTL de 7 días.

**Límites del alcance:** el sensor XKC-Y23A-NPN requiere un recipiente no metálico compatible y entrega detección binaria puntual, no volumen en mililitros ni porcentaje; el controlador registra fases aplicadas por software (`idle`, `powered`, `recovering`) y pulsos finalizados, no caudal pulverizado ni corriente eléctrica del motor.

### 1.3 Casos de uso

El diagrama y la especificación detallada de los **10 casos de uso (`CU01–CU10`)** con actor, precondiciones, disparador, flujos principal/alternativo/excepción, postcondiciones, requerimientos y trazabilidad a código y pruebas se documentan íntegramente en [diseno.md](diseno.md#1-casos-de-uso-del-sistema).

| ID | Caso de uso | Actor principal | RF asociados | Caso de prueba |
|---|---|---|---|---|
| **CU01** | Configurar red WiFi mediante portal cautivo | Operador local | RF16 | F07 |
| **CU02** | Vincular y desvincular dispositivo por código autorizado | Usuario Alexa / Administrador | RF7, RF8, RF9 | F02 |
| **CU03** | Consultar estado de sensores, actuadores y parámetros | Usuario Alexa | RF4, RF6, RF14 | F02 |
| **CU04** | Activar dosificación por comando de voz | Usuario Alexa | RF3, RF5 | F02, F03 |
| **CU05** | Dosificar automáticamente por detección PIR en el Edge | Objeto Inteligente ESP32 | RF1, RF12, RF13 | F01, F03 |
| **CU06** | Supervisar nivel puntual de líquido e indicador RGB | Objeto Inteligente ESP32 | RF1, RF12, RF13 | F01, F03 |
| **CU07** | Configurar modo automático e intervalo mínimo | Usuario Alexa | RF3, RF14 | F02, F03 |
| **CU08** | Operar sin conexión y sincronizar al reconectar | Objeto Inteligente ESP32 | RF2, RF3, RF13 | F05 |
| **CU09** | Validar y almacenar histórico idempotente en DynamoDB | AWS IoT Rule / Lambda | RF10, RF11, RF12 | F04 |
| **CU10** | Exportar y consultar reportes para toma de decisiones | Operador local / Usuario | RF17, RF18 | F08 |

### 1.4 Requerimientos funcionales (`RF1–RF19`)

> `RF15` (diseño de mockups en Práctica 4) queda sustituido explícitamente por `RF17` según §2.1 de [Proyecto_final.md](../../Proyecto_final.md); el archivo histórico [reportes.html](../practica4/reportes.html) se conserva sin modificar.

| ID | Requerimiento funcional | Implementación | Prueba | Estado actual |
|---|---|---|---|---|
| **RF1** | Capturar lecturas de PIR y nivel tras estabilización/filtrado sin interferencias | `Ambientador::updateSensor`, `LevelIndicator::update` | F01, F03 | PIR y nivel funcionales observados por operador; evidencia documental y medición **pendiente/No verificado** |
| **RF2** | Reportar sensores, actuadores, tiempos e ID único `messageId` en `reported` | `Ambientador::capture`, `TelemetryQueue` | F01, F04 | Implementado; reporte/Shadow físico **No verificado** (pendiente corroborar con exportaciones) |
| **RF3** | Aplicar `delta` / `/get/accepted`, persistir en NVS y confirmar en `reported` | `Ambientador::onMessage`, `applyDesired` | F02, F05 | Lógica local sin internet observada por operador; aplicación `desired`/NVS/`reported` **No verificado** |
| **RF4** | Consultar lecturas recientes de sensores por voz desde Alexa Test | `ConsultarSensorIntent`, `ConsultarNivelIntent` | F02 | Operador reporta consultas, con inconsistencia de vinculación efectiva y `AMAZON.FallbackIntent`; integración **No verificado** |
| **RF5** | Ejecutar dosificación por voz escribiendo exclusivamente en `desired` | `ActivarIntent`, `AmbientadorSkill::command` | F02, F03 | Operador reporta comandos; escritura `desired`/activación por voz en vivo **No verificado** |
| **RF6** | Consultar estado aplicado de actuadores (motor y LED RGB) | `ConsultarMotorIntent`, `ConsultarLedIntent` | F02 | Operador reporta consultas; confirmación en vivo **No verificado** |
| **RF7** | Mantener vinculación persistente usuario ↔ Thing en DynamoDB | `AmbientadorVinculaciones`, `bind_code` | F02 | Generación de código asociada a usuario específico observada; persistencia/vinculación efectiva en DynamoDB **No verificado** |
| **RF8** | Atender múltiples usuarios de Alexa resolviendo su Thing por solicitud | `ConsistentRead=True` por `context.System.user.userId` | F02 | Cubierto en tests locales; 2 cuentas reales **No verificado** |
| **RF9** | Administrar vinculación (alta por código autorizado, reemplazo y baja) | `VincularCodigoIntent`, `DesvincularIntent`, `prepare_pairing.py` | F02 | Modelo con 13 intents personalizados y 4 integrados y código de 8 dígitos/60 min generados según operador; alta efectiva y baja en vivo **No verificado** |
| **RF10** | Disparar regla AWS IoT desde `/shadow/update/accepted` hacia Lambda | `infra/history-rule.sql`, `StorageFunction` | F04 | SQL v4/v5 preparada; despliegue v5 y prueba física **No verificado** |
| **RF11** | Validar tipos/rangos, descartar inválidos, enriquecer y almacenar en DynamoDB | `validate_record`, `store_record` (`storage_function.py`) | F04 | Cubierto en `test_storage.py` y `test_motor_contract.py`; despliegue v5 y F04 físico **No verificado** |
| **RF12** | Registrar eventos de actuadores (motor y RGB) con origen `voz` o `edge` | `Ambientador::capture`, `event` en `storage_function.py` | F03, F04 | Cubierto en tests v5 y C++; eventos físicos **No verificado** |
| **RF13** | Ejecutar lógica automática en Edge (PIR/intervalo, aviso RGB sin bloqueo) | `Ambientador::updateSensor`, `DcMotor`, `LevelIndicator` | F03, F05 | Observada por operador: PIR→motor, retorno del atomizador, RGB por nivel y motor operativo con nivel bajo, también sin internet; tiempos medidos **No verificado** |
| **RF14** | Reportar, consultar y modificar modo automático e intervalo por Alexa/Shadow | `automatic`, `cooldownSeconds` en Shadow/NVS/Alexa | F02, F03 | Cubierto en tests; Alexa/Shadow en vivo **No verificado** |
| **RF16** | Conectar a WiFi mediante portal cautivo `WiFiManager`, persistir y reabrir sin reflashear | `NetworkManager` (`WiFiManager 2.0.17`), comando serial `WIFI` | F07 | AP y portal desde celular, nueva red, asociación, reapertura `WIFI` y rechazo con credenciales incorrectas observados por operador; persistencia tras reinicio y tiempos **No verificado** |
| **RF17** | Implementar reportes con datos reales de DynamoDB, indicadores de decisión y filtros por Thing/fechas | `reports/web/`, `reports/repository.py`, `reports/exporter.py` | F08 | Operador confirma filtros, estado del líquido, activaciones por origen, actualización automática, descarga y visualización de datos reales; procedencia e indicadores cuantitativos pendientes de corroborar con exportación |
| **RF18** | Documentar y automatizar flujo DynamoDB → reportes indicando frecuencia de actualización | `scripts/export_reports.py`, `scripts/serve_reports.py` | F08 | Flujo implementado y dashboard observado por operador; actualidad/procedencia física **No verificado** |
| **RF19** | Atender observaciones y recomendaciones de la Práctica 4 con evidencia trazable | [observaciones.md](observaciones.md) | Auditoría RF19 | O06, O12 y O14 cerradas; O01–O03, O05, O07–O11, O13 y O15 con observación operativa/tests y evidencia documental o medición pendiente (ver §6) |

### 1.5 Requerimientos no funcionales

| ID | Atributo | Meta declarada (media y máximo cuando aplica) | Método de verificación | Estado actual |
|---|---|---|---|---|
| **RNF01** | Respuesta indicador de nivel | `level_to_rgb ≤ 1 200 ms` (10 repeticiones) | F01 / `analyze_measurements.py` | **No verificado** |
| **RNF02** | Respuesta automática PIR → motor | `pir_to_motor ≤ 100 ms` (10 repeticiones) | F03 / `analyze_measurements.py` | **No verificado** |
| **RNF03** | Latencia voz → inicio de motor | `voice_to_motor ≤ 5 000 ms` (10 repeticiones) | F02 / `analyze_measurements.py` | **No verificado** |
| **RNF04** | Frecuencia de reporte periódico | `≤ 65 s` en operación estable (`REPORT_MS = 60 000`) | F06 / serial e histórico | **No verificado** |
| **RNF05** | Integridad de almacenamiento | `≥ 99 %` de `messageId` únicos publicados vs DynamoDB | F04 / `analyze_evidence.py` | **No verificado** |
| **RNF06** | Latencia de almacenamiento visible | `storage_visibility ≤ 5 000 ms` por lectura consistente (10 repeticiones) | F04 / `observe_storage.py` | **No verificado** |
| **RNF07** | Temporización de motor DC | Pulso inicial diseño `500 ms`; recuperación `≥ 3 000 ms` | F01, F03 / hardware + `test_dc_motor.cpp` | Pulso/recuperación configurados y confirmados cualitativamente por operador, sin medición instrumental; medición **No verificado** |
| **RNF08** | Reconexión y `desired` pendiente | `reconnection ≤ 30 000 ms` (10 repeticiones) sin duplicar `activationId` | F05 / `analyze_measurements.py` | **No verificado** |
| **RNF09** | Operación sin conexión | Control PIR/motor/RGB continuo y cola RAM 32 registros | F05 / serial y DynamoDB | Lógica local sin internet observada por operador; cola/sincronización **No verificado** |
| **RNF10** | Estabilidad prolongada | Operación continua `≥ 30 min` sin reinicios ni bloqueos | F06 / serial + dashboard | Sin reinicios inesperados observados durante las pruebas realizadas (duración no especificada); ≥30 min **No verificado** |
| **RNF11** | Configuración de red por portal | `wifi_association ≤ 30 000 ms`; `portal_operator ≤ 120 000 ms` (10 repeticiones cada una) | F07 / video y CSV | Portal/asociación/reapertura observados por operador; tiempos (10 repeticiones) y persistencia tras reinicio **No verificado** |
| **RNF12** | Actualidad de los reportes | `report_freshness ≤ 45 000 ms` (10 repeticiones; refresco 30 s / UI 5 s) | F08 / `observe_storage` + `browserFirstSeen` | **No verificado** |
| **RNF13** | Costo y seguridad | Consumo mensual dentro de capa gratuita (incluyendo reportes), mínimo privilegio y cero secretos expuestos | `estimate_usage.py`, `GetFreeTierUsage`, políticas IAM | Verificado 10 dic 2026: cuenta FREE/ACTIVE, consumo dic USD 0,00 (Cost Explorer); consumo v5 tras despliegue pendiente **No verificado** |

---

## 2. Análisis y Diseño

### 2.1 Diagrama de bloques y arquitectura del sistema

Los diagramas completos actualizados al motor DC, puente L298N, `NetworkManager` (`WiFiManager 2.0.17`), Shadow v5, regla IoT y subsistema de reportes están documentados en [diseno.md](diseno.md#2-diagramas-de-bloques-y-arquitectura-del-sistema):
- **Bloques del objeto inteligente:** entradas (`HC-SR501` en `GPIO27`, `XKC-Y23A-NPN` en `GPIO26`, USB serial `WIFI` y alimentación 9 V DC → `LM2596`), procesamiento (`Ambientador`, `LevelIndicator`, `DcMotor`, `NetworkManager`, `NVS`, `TelemetryQueue`) y salidas (`L298N` → Motor DC 3 V, `LED RGB` con 220 Ω por canal, cliente `MQTT TLS` puerto 8883).
- **Arquitectura general:** Alexa Test (`es-ES`) → Lambda `Alexa` → `AmbientadorVinculaciones` + `Device Shadow` ↔ ESP32; `Shadow /update/accepted` → IoT Rule `ambientador_p4_history` → Lambda `StorageFunction` → `HistoryTable` → Exportador local `export_reports.py` (`Query` solo lectura) → Servidor local `serve_reports.py` → Dashboard navegador.

### 2.2 Circuito eléctrico actualizado

El diagrama eléctrico actualizado se presenta en [circuito.svg](circuito.svg), y las instrucciones borne a borne junto con la secuencia segura de energización se detallan en [conexiones-circuito.md](conexiones-circuito.md) y [motor-dc.md](motor-dc.md).

| Señal / Módulo | Asignación en firmware o diseño | Estado de verificación |
|---|---|---|
| **PIR HC-SR501 (`OUT`)** | `GPIO27` (`PIR_PIN`), VCC 5 V sensores, GND común | Implementado en `Ambientador.cpp`; tensión `OUT ≤ 3,3 V` en montaje final **No verificado** |
| **XKC-Y23A-NPN (`OUT`)** | `GPIO26` (`kLevelPin`, `INPUT_PULLUP`), VCC 5 V sensores, GND común | Implementado en `LevelIndicator.cpp`; polaridad con líquido real **No verificado** |
| **LED RGB cátodo común** | `GPIO21` (R), `GPIO22` (G), `GPIO23` (B) con `220 Ω` por color; cátodo a GND común | Implementado en `LevelIndicator.cpp`; brillo/corriente con LED físico **No verificado** |
| **L298N Canal A (`ZX-040`)** | `GPIO18 → ENA` directo (sin jumper ENA ni R 10 kΩ), `GPIO19 → IN1`, `GPIO25 → IN2`, `OUT1/OUT2 → Motor DC` | Implementado en `DcMotor.h/.cpp`; origen de **5 V lógicos (`5V-EN`)** y comportamiento `ENA` en reset **No verificado** |
| **Potencia motor (`9 V → LM2596 → Vs`)** | Adaptador 9 V DC → `LM2596` → `Vs` L298N; masa estrella común | Documentado en diseño; tensión `Vs` bajo carga, corriente de arranque y retorno mecánico **No verificado** |
| **ESP32 alimentación y portal** | USB 5 V (sin unir con 5 V externos) + comando serial `WIFI` a 115200 baudios | Implementado en `NetworkManager.cpp`; operación en placa **No verificado** |

**Restricción de seguridad documentada:** al prescindir de resistencia pull-down externa de 10 kΩ en `ENA` (`GPIO18`), el firmware fija `ENA=LOW` al inicio de `DcMotor::begin()`, pero no garantiza el estado eléctrico antes de ejecutar `begin()` ni durante un reset. Las pruebas deben hacerse con supervisión manteniendo la potencia del motor desconectada al encender, reiniciar o programar el ESP32.

### 2.3 Clases, estados y secuencias

Las especificaciones UML y de comportamiento actualizadas se encuentran integradas en [diseno.md](diseno.md):
- **Diagrama de clases firmware ([diseno.md §4.1](diseno.md#41-diagrama-de-clases-del-firmware-esp32)):** `Ambientador` compone `DcMotor` (`kPulseMs=500`, `kRecoveryMs=3000`), `LevelIndicator`, `TelemetryQueue` (capacidad 32) y `NetworkManager` (dueño único de `WiFiManager` en tarea núcleo 0, pila 8192 B).
- **Diagrama de componentes Backend y Reportes ([diseno.md §4.2](diseno.md#42-diagrama-de-componentes-de-backend-aws-y-subsistema-de-reportes)):** `AmbientadorSkill`, módulo `storage_function.py`, `reports/repository.py`, `reports/exporter.py` y módulos web `app.js`/`metrics.mjs`.
- **Estados de conectividad y control ([diseno.md §5](diseno.md#5-diagramas-de-estados)):** máquinas de estados de `NetworkManager` (`Asociacion`, `Portal`, `Conectado`) y máquinas ortogonales de control Edge (`Modo`, `MotorDC`: `recovering → idle ↔ powered`, e `IndicadorRGB`: `off → green ↔ red`).
- **Diagramas de secuencia ([diseno.md §6](diseno.md#6-diagramas-de-secuencia)):** consultas por voz, activación por voz del motor DC, automatización PIR/nivel en Edge, vinculación por código autorizado, almacenamiento idempotente y flujo completo hasta el dashboard.

**Justificación de ubicación de la lógica (Edge vs Nube) y frecuencia de reporte:**
- La detección PIR, el filtrado de nivel (500 ms), la indicación RGB y el control temporal de `DcMotor` (500 ms / 3000 ms) residen en el **Edge** porque exigen latencia baja (`≤100 ms`), determinismo sin esperas bloqueantes y continuidad operativa durante cortes de WiFi o apertura del portal.
- La vinculación multiusuario, validación de frescura, control de versión del Shadow e inserción idempotente en histórico residen en la **Nube** (`Lambda` + `IoT Rule`), mientras que los análisis sobre series temporales (reposición, ciclos por origen, huecos y secuencia de nivel bajo ≥ 48 h) se ejecutan en el subsistema de reportes de solo lectura sobre DynamoDB sin añadir una Lambda periódica de alertas que incremente costos o falsos positivos.
- El reporte periódico cada `60 s` (con eventos inmediatos separados al menos `2 s`) y la ventana de frescura en Alexa de `180 s` equilibran actualidad para consultas por voz y contención de consumo en AWS IoT Core y DynamoDB.

### 2.4 Shadow clásico, IoT Rule, DynamoDB, Alexa y Reportes

- **Device Shadow (contrato v5):** documentado en [contratos.md](contratos.md) y [motor-dc.md](motor-dc.md), con ejemplo completo en [shadow-motor.example.json](../../infra/shadow-motor.example.json). `desired` admite únicamente `automatic`, `cooldownSeconds` y `activationId`. `reported` añade `schemaVersion=5`, `motorState` (`idle|powered|recovering`), `motorEnabled`, `motorPulseMs`, `motorRecoveryMs` y anula los campos heredados `servoState`/`servoAngle`.
- **Regla de AWS IoT ([history-rule.sql](../../infra/history-rule.sql)):**
  ```sql
  SELECT state.reported AS reported, topic(3) AS thingName, timestamp() AS receivedAtMs
  FROM '$aws/things/+/shadow/update/accepted'
  WHERE (state.reported.schemaVersion = 4 OR state.reported.schemaVersion = 5)
  AND clientToken = state.reported.messageId
  ```
- **Modelo DynamoDB ([diseno.md §7](diseno.md#7-modelo-de-datos-en-dynamodb-y-patrones-de-acceso)):** `AmbientadorVinculaciones` (`PK: userId`, `PAY_PER_REQUEST`, almacena vínculos y permisos temporales `pair#<sha256>`) e `HistoryTable` (`PK: thingName`, `SK: <observedAtMs_13d>#<messageId>`, `1 RCU / 5 WCU`, TTL `expiresAt` a 7 días y prefijo `0000000000000#` para registros sin reloj). Permite `Query` exacta por intervalo sin `Scan` ni índices secundarios.
- **Skill Alexa (`es-ES`):** definida en [interaction-model.es-ES.json](../../alexa/interaction-model.es-ES.json) bajo invocación `ambientador inteligente`, con `VincularCodigoIntent` (`AMAZON.NUMBER` de 8 dígitos), consultas de sensores/actuadores/parámetros y comandos sobre `desired`.
- **Reportes implementados y herramienta elegida ([reportes.md](reportes.md)):** se eligió una aplicación web estática local (`HTML/CSS/JS` + SVG nativo) servida en `127.0.0.1:8765` y alimentada por un exportador Python (`boto3`). Esta elección permite versionar todo el código y pruebas automáticas en Git, evita costos de plataformas externas de BI y garantiza que el navegador jamás posea credenciales AWS ni permisos de escritura.
  - **Reporte 01 (Reposición):** nivel puntual actual/último del período, antigüedad (advertencia > 180 s), descensos `green → red` (separando arranques `off → red`) y cronología → apoya la decisión de reponer líquido o diagnosticar conectividad.
  - **Reporte 02 (Uso / Operación):** conteo de ciclos finalizados (`powered → recovering` en v5 y `returning → idle` en v4) agrupados por origen `edge`/`voz` y por hora, más modo/intervalo aplicados y tabla paginada → apoya la decisión de ajustar `cooldownSeconds` mediante Alexa.
  - **Panel de Calidad:** registros sin reloj, huecos > 180 s, secuencias bajas ≥ 48 h, arranques, descartes `droppedRecords` máximos por arranque, duplicados y registros TTL vencidos excluidos.

---

## 3. Desarrollo e Implementación

### 3.1 Estructura del proyecto y tecnologías

| Componente | Tecnología / Versión verificada | Archivo(s) clave |
|---|---|---|
| Microcontrolador y toolchain | ESP32 DOIT DEVKIT V1 · `espressif32@6.9.0` · `WiFiManager@2.0.17` · `PubSubClient@2.8` · `ArduinoJson@6.21.5` | [platformio.ini](../../firmware/platformio.ini) |
| Firmware C++ orientado a objetos | Clases `Ambientador`, `DcMotor`, `LevelIndicator`, `TelemetryQueue`, `NetworkManager` | [firmware/include/](../../firmware/include/), [firmware/src/](../../firmware/src/) |
| Backend Serverless | Python 3.13 · `boto3` · `unittest` · `ruff` | [lambda_function.py](../../backend/lambda_function.py), [storage_function.py](../../backend/storage_function.py) |
| Infraestructura como código | CloudFormation JSON + SQL IoT `2016-03-23` | [practica4-stack.template.json](../../infra/practica4-stack.template.json), [history-rule.sql](../../infra/history-rule.sql) |
| Exportador y dashboard | Python `repository.py`/`exporter.py` + `HTML/JS` ES Modules | [reports/](../../reports/), [export_reports.py](../../scripts/export_reports.py), [serve_reports.py](../../scripts/serve_reports.py) |

### 3.2 Implementación del firmware y portal cautivo (RF16)

- [NetworkManager.cpp](../../firmware/src/NetworkManager.cpp) encapsula `WiFiManager 2.0.17` en modo no bloqueante (`setConfigPortalBlocking(false)`, `setConfigPortalTimeout(180)`) dentro de una tarea FreeRTOS en el núcleo 0 (`xTaskCreatePinnedToCore`, 8192 bytes de pila). El bucle principal (`Ambientador::tick()`) no ejecuta llamadas HTTP del portal ni esperas de asociación WiFi; comunica el comando serial `WIFI` mediante `std::atomic<bool> reopen` y suspende intentos MQTT mientras `portal` está activo.
- [DcMotor.cpp](../../firmware/src/DcMotor.cpp) implementa la máquina de estados `Recovering → Idle → Powered → Recovering` usando aritmética sin signo de `millis()` sin `delay()`. En `begin()` fija `ENA=LOW` (GPIO18) e inicia espera de `kRecoveryMs = 3000 ms`. En `start()` habilita `IN1=HIGH`, `IN2=LOW`, `ENA=HIGH` durante `kPulseMs = 500 ms` (valor inicial de diseño restaurado en esta revisión; la versión previa tenía `1500 ms` sin calibración física ni coincidencia con la prueba C++).
- [LevelIndicator.cpp](../../firmware/src/LevelIndicator.cpp) lee `GPIO26` con `INPUT_PULLUP`, filtra rebotes durante `500 ms` y controla por PWM (canales 12–14) rojo o verde sin inhibir la activación del motor.
- [TelemetryQueue.cpp](../../firmware/src/TelemetryQueue.cpp) gestiona una cola circular en RAM de 32 elementos con `messageId` único (`p4-<24hex>-<seq>`) usado como `clientToken`, retirando el encabezado solo tras recibir `/update/accepted`.
- Plantillas seguras sin secretos versionadas en [secrets.example.h](../../firmware/include/secrets.example.h) y [portal_secrets.example.h](../../firmware/include/portal_secrets.example.h); las credenciales reales permanecen en archivos locales ignorados generados/preservados por [prepare_portal.py](../../scripts/prepare_portal.py).
- **Observación funcional directa del operador (prototipo físico, 10 dic 2026; evidencia documental pendiente):** firmware actualizado cargado en el ESP32; PIR funcional con activación del motor DC y accionamiento/retorno correctos del atomizador; sensor de nivel funcional con LED rojo ante nivel bajo y verde ante nivel suficiente, sin bloquear el motor con nivel bajo; lógica local sin internet; sin reinicios inesperados durante las pruebas realizadas; tierra común entre componentes; pulso de 500 ms y recuperación de 3000 ms confirmados cualitativamente (sin medición instrumental); AP WiFi y portal cautivo accesibles desde celular, con nueva red/asociación funcionales, reapertura por `WIFI` operativa y conexión impedida con credenciales incorrectas.

### 3.3 Backend Alexa, Lambda de almacenamiento y reportes (RF17–RF18)

- [lambda_function.py](../../backend/lambda_function.py) valida `applicationId` y `userId`, resuelve vinculaciones mediante lectura consistente, implementa `bind_code()` consultando `pair#<sha256>` (validando cuenta autorizada, expiración y `DescribeThing`) y mantiene concurrencia optimista (`version`) en `command()` escribiendo exclusivamente en `desired`. Incluye compatibilidad de lectura para `motorState` (v5) y `servoState` (v4).
- [storage_function.py](../../backend/storage_function.py) valida estrictamente tipos (`type(value) is int` para evitar falsos enteros de `bool`), rangos, consistencia de `ledColor`, `motorEnabled == (motorState == "powered")` y transiciones válidas, ejecutando `put_item` con `ConditionExpression="attribute_not_exists(recordKey)"`.
- [repository.py](../../reports/repository.py) y [exporter.py](../../reports/exporter.py) ejecutan consultas `Query` paginadas (`LastEvaluatedKey`) respetando límites globales (`100` páginas, `5000` filas, `20` RCU, `25 s`, `≤ 1 RCU/s`), validan filas, descartan registros TTL expirados, deduplican por `(thingName, messageId)` y reemplazan atómicamente `snapshot.json` y `status.json`. [serve_reports.py](../../scripts/serve_reports.py) expone únicamente `reports/web/` en `127.0.0.1:8765` rechazando rutas privadas y escrituras HTTP.

### 3.4 Configuraciones AWS, Alexa y principio de mínimo privilegio

El detalle sanitizado de políticas exportadas se encuentra en [configuraciones-aws-sanitizadas.md](../../evidencias/proyecto-final/configuraciones-aws-sanitizadas.md) y el historial de despliegue en [despliegue-aws.md](despliegue-aws.md):

- **Autenticación AWS:** sesión CLI correcta según operador en consultas recientes y verificación previa (10 dic 2026) con `aws sts get-caller-identity`. **Discrepancia de región por resolver:** consultas recientes en `us-east-2` frente a `us-east-1` registrada anteriormente (§3.4/§5.1 previos); no se adopta una región como definitiva sin corroborar configuración/exports.
- **Estado remoto previo (v4, 6–7 dic 2026):** stack `ambientador-p4` (`UPDATE_COMPLETE`), regla `ambientador_p4_history` habilitada, TTL `expiresAt` activo, certificado de `thing` y política de invocación Alexa restringida. **Consultas recientes según operador:** Thing `thing` registrado y tablas `AmbientadorVinculaciones` y `ambientador-p4-HistoryTable-YBDZ42IAGZOK` existentes, sin bloqueos SCP observados en dichas consultas; permisos de despliegue/escritura aún pendientes de verificar.
- **Restricción SCP (estado por reconciliar):** se documentó un SCP que deniega `iot:*`, `dynamodb:*`, `lambda:*` y `cloudformation:*`; en las consultas recientes no se observaron bloqueos SCP, pero el despliegue efectivo v5 tampoco está confirmado. Se declara **No verificado** el alcance efectivo de SCP/permisos hasta corroborarlo con exportaciones/consultas de despliegue autorizadas.
- **Migración v5 y Alexa:** el código local soporta v5; el despliegue efectivo v5 sigue sin confirmar. Según operador, el modelo [interaction-model.es-ES.json](../../alexa/interaction-model.es-ES.json) tiene 13 intents personalizados y 4 integrados, y la generación del código de 8 dígitos (60 min, asociado a un usuario, con archivo privado) es correcta; la vinculación efectiva presenta inconsistencia pendiente (con `AMAZON.FallbackIntent`), por lo que la integración completa **No verificado**.
- **Mínimo privilegio:** la política IoT restringe `Connect/Publish/Subscribe/Receive` al cliente y tópicos Shadow del Thing; `StorageRole` solo permite `dynamodb:PutItem` en `HistoryTable` y logs propios; `reports-read-policy` concede únicamente `dynamodb:Query` con condición `dynamodb:LeadingKeys`; el rol de Lambda Alexa restringe IoT a los Things autorizados (`thing`, `ambientador-dos`) y DynamoDB a `AmbientadorVinculaciones` (el comodín en `logs:CreateLogGroup` se justifica por creación inicial del grupo y puede retirarse en endurecimiento productivo).

### 3.5 Frecuencia de reporte y estimación de costos

Ejecución real de [estimate_usage.py](../../scripts/estimate_usage.py) (1 Thing, 30 días, 2 h/día, periodo de reporte 60 s, más sesión de reportes de 60 refrescos/10 consultas cada uno):
- Registros y disparos de regla: `9 180` | Presupuesto mensajes MQTT: `40 320` | Unidades Shadow: `20 760`
- Invocaciones Lambda: `9 780` (`244,5 GB-s` a 128 MB y 200 ms) | Escrituras DynamoDB: `9 780` (`18 360 WCU-unidades` a 2 KB)
- Almacenamiento histórico (retención TTL 7 días): `~4,39 MB` (`4 386 816 bytes`)
- Consumo ejemplo de reportes: `900` unidades de lectura eventual (`0,5 RCU` promedio; lectura consistente de pruebas consume el doble).

**Verificación de capa gratuita el 10 de diciembre de 2026:** cuenta en plan `FREE` / `ACTIVE` con USD 119,93 de crédito restante (vencimiento `2027-05-07`). Consumo acumulado en diciembre (1–11 dic) verificado mediante AWS Cost Explorer: **USD 0,00** (`usage: []`, sin cargos). Revalidado con `aws ce get-cost-and-usage`. Una alerta de presupuesto no garantiza gasto cero; se mantiene el monitoreo antes de cualquier activación remota.

---

## 4. Pruebas y Validaciones

### 4.1 Pruebas automatizadas y compilación ejecutadas (9 de diciembre de 2026)

| Suite / Herramienta | Resultado observado tras corrección `kPulseMs = 500` | Alcance / Límite |
|---|---|---|
| C++ `DcMotor.cpp` + `test_dc_motor.cpp` (MSVC `/std:c++17`) | **Aprobado** (`DcMotor: timing, recovery, reset and rollover checks passed`) | Valida máquina de estados, límites 499/500 y 2999/3000 ms, reset y desbordamiento `millis()`; no valida corriente ni movimiento físico |
| PlatformIO `esp32doit-devkit-v1` | **SUCCESS** (6,35 s · RAM 48 276 B [14,7 %] · Flash 1 045 153 B [79,7 %]) | Compilación verificada el 10 dic; carga posterior en placa reportada por operador (§4.3), sin evidencia documental adjunta |
| PlatformIO `compile-check` | **SUCCESS** (21,03 s · RAM 48 276 B [14,7 %] · Flash 1 041 361 B [79,4 %]) | Compilación con secretos ficticios; nunca cargar en hardware |
| Python `unittest discover -s tests -v` | **78 / 78 OK** (0,732 s) | Usa dobles de AWS; no sustituye ejecución remota |
| Análisis estático `ruff check backend scripts reports tests` | **All checks passed!** | Cumplimiento de estilo y calidad PEP 8 |
| JavaScript `node --test tests/test_dashboard.mjs` | **12 / 12 OK** (179 ms) | Lógica de métricas, filtros, UTC−4, TTL, v4/v5 y calidad |
| CloudFormation `cfn-lint` | **Exit code 0** | Validación sintáctica/estructural de plantilla preparada en `.local/deployment/` |
| Navegador Playwright (`tests/browser_dashboard.py`) | **Aprobado** (filtros, paginación, descarga, ventana vacía, error, actualización y móvil OK) | Renderizado Chromium con datos sintéticos v4/v5; capturas guardadas en `.local/dashboard-tests/` | Ejecutado con éxito en esta sesión; datos sintéticos, no sustituyen ejecución física |
| Índice de evidencias (`scripts/index_evidence.py`) | **Ejecutado** (5 archivos, 0 grupos duplicados) | Manifiesto SHA-256 en `.local/evidence-final-index.json`; evidencias locales indexadas sin duplicados |

### 4.2 Casos de prueba integrados (`F01–F08`)

El detalle completo de objetivos, precondiciones, datos, procedimiento, criterios y métodos de medición de `F01–F08` está definido en [pruebas.md](pruebas.md#3-casos-de-prueba-integrados-f01f08). Estado actual de los ocho casos integrados:

| Caso | Cobertura | Métrica / Umbral exigido (≥10 repeticiones) | Estado actual |
|---|---|---|---|
| **F01** | Sensores PIR/XKC, RGB y montaje motor DC | `level_to_rgb ≤ 1 200 ms`, estabilidad eléctrica | Funcional observado por operador (PIR, nivel, RGB, atomizador/retorno); tiempos/medición eléctrica y evidencia documental **No verificado** |
| **F02** | Alexa Test y 2 cuentas reales (código, consultas, comandos) | `voice_to_motor ≤ 5 000 ms`, aislamiento multiusuario | Generación de código/usuario y modelo (13+4 intents) según operador; vinculación efectiva con inconsistencia/Fallback, latencia y 2ª cuenta **No verificado** |
| **F03** | Reglas Edge (flanco PIR, intervalo, no bloqueo por nivel bajo) | `pir_to_motor ≤ 100 ms`, pulso 500 ms / recup. ≥ 3000 ms | Observado por operador, incl. sin internet y con nivel bajo; latencias/pulso medidos instrumentalmente **No verificado** |
| **F04** | Almacenamiento v5 e integridad DynamoDB | `storage_visibility ≤ 5 000 ms`, integridad `≥ 99 %` por `messageId` | Tablas existentes según operador; Shadow activo, regla, nuevos registros, despliegue v5 e integridad **No verificado** (pendiente corroborar con exportaciones) |
| **F05** | Caída de red, control Edge y reconexión con `desired` pendiente | `reconnection ≤ 30 000 ms`, 0 duplicados `activationId` | Operación local sin internet observada; reconexión/`desired` pendiente, tiempos y duplicados **No verificado** |
| **F06** | Estabilidad prolongada y consumo real | Operación continua `≥ 30 min`, 0 reinicios | Sin reinicios inesperados durante las pruebas realizadas; ensayo ≥30 min **No verificado** |
| **F07** | Portal cautivo `WiFiManager` y reapertura USB `WIFI` | `wifi_association ≤ 30 000 ms`, `portal_operator ≤ 120 000 ms` | AP/portal en celular, nueva red, asociación, reapertura `WIFI` y credenciales incorrectas observados; tiempos (10 repeticiones) y persistencia tras reinicio **No verificado** |
| **F08** | Dashboard real, filtros, errores y actualidad | `report_freshness ≤ 45 000 ms` | Operador confirma filtros Thing/fechas, estado, activaciones por origen, actualización automática, descarga y datos reales; procedencia/indicadores cuantitativos y frescura medida pendientes de corroborar con exportación |

### 4.3 Naturaleza de la evidencia (operador vs automatizada vs experimental)

- **Observación funcional directa del operador (10 dic 2026):** funcionamiento cualitativo descrito en §3.2/§4.2 (físico, portal/WiFi, generación de código, AWS consultas recientes, Alexa y dashboard). Evidencia documental (fotos/video, serial, capturas, exportaciones) **pendiente** de adjuntar en anexos.
- **Evidencia automatizada:** compilación, tests C++/Python/JS, `cfn-lint`, Ruff y Playwright con datos sintéticos (§4.1); no acredita por sí sola el comportamiento físico ni la integración remota v5.
- **Medición experimental:** tiempos con ≥10 repeticiones (media/máximo), ensayo ≥30 min e integridad por `messageId` **No verificado**; no se declaran tiempos, promedios ni voltajes sin instrumentos/registros adjuntos.

---

## 5. Resultados

### 5.1 Resultados comprobados de ingeniería de software y verificación remota previa

- **Consistencia de código y pruebas:** la corrección de `DcMotor::kPulseMs` (`1500 → 500`) resolvió el fallo de aserción en `tests/firmware/test_dc_motor.cpp` (línea 39) y unificó código, contrato v5 y documentación, manteniendo una ocupación estática del firmware real de `48 276 bytes` de RAM (`14,7 %`) y `1 045 153 bytes` de Flash (`79,7 %`).
- **Compilación PlatformIO recompilada el 10 de diciembre:** **SUCCESS** (6,35 s · RAM 48 276 B [14,7 %] · Flash 1 045 153 B [79,7 %]).
- **Prueba de navegador Playwright (`tests/browser_dashboard.py`):** aprobada en esta sesión (filtros, paginación, descarga, ventana vacía, manejo de error, actualización de datos y vista móvil OK). Los datos usados son sintéticos y las capturas quedan en `.local/dashboard-tests/`; no constituyen evidencia física de RF17.
- **Índice de evidencias (`scripts/index_evidence.py`):** ejecutado sobre `evidencias/proyecto-final/` con resultado de 5 archivos indexados, 0 grupos duplicados detectados y manifiesto SHA-256 guardado en `.local/evidence-final-index.json`.
- **Autenticación AWS:** verificación previa por CLI/`sts` (10 dic 2026) y consultas recientes correctas según operador; **discrepancia de región por resolver** (`us-east-2` reciente vs `us-east-1` previa).
- **Capa gratuita verificada el 10 de diciembre de 2026:** cuenta en plan `FREE` / `ACTIVE` con USD 119,93 de crédito restante (vencimiento `2027-05-07`). Consumo acumulado en diciembre (1–11 dic) verificado mediante AWS Cost Explorer: **USD 0,00**.
- **Restricción SCP por reconciliar:** documentada previamente como denegación de `iot:*`, `dynamodb:*`, `lambda:*` y `cloudformation:*`; en consultas recientes el operador no observó bloqueos SCP, pero permisos de despliegue/escritura y despliegue v5 siguen **No verificados**.
- **Verificación remota previa (v4, 8 dic UTC / 7 dic Bolivia):** el flujo `Shadow → IoT Rule → StorageFunction → DynamoDB` registró un evento sintético observado mediante lectura consistente en `4 394 ms` (3 intentos), confirmó deduplicación (`duplicate`) y validó la respuesta de bienvenida por código en Alexa Lambda; **no constituye evidencia física del motor DC ni de la versión v5**.

### 5.2 Resultados físicos observados por el operador y mediciones pendientes

- **Observación funcional directa del operador (sin medición instrumental ni evidencia documental adjunta aún):** ESP32 con firmware actualizado; PIR funcional, activación del motor DC por movimiento, accionamiento mecánico correcto y retorno del atomizador; sensor de nivel funcional, LED rojo con nivel bajo y verde con nivel suficiente, motor operativo incluso con nivel bajo; lógica local sin internet; sin reinicios inesperados durante las pruebas realizadas; tierra común entre componentes; pulso de 500 ms y recuperación de 3000 ms confirmados solo cualitativamente; AP WiFi/portal cautivo desde celular, nueva red y asociación funcionales, reapertura `WIFI` operativa y credenciales incorrectas que impiden la conexión.
- **AWS según operador (consultas recientes):** autenticación CLI correcta, Thing `thing` registrado, tablas `AmbientadorVinculaciones` y `ambientador-p4-HistoryTable-YBDZ42IAGZOK` existentes, sin bloqueos SCP observados; región reciente `us-east-2` (discrepancia con `us-east-1` previa por resolver). Permisos de despliegue/escritura, despliegue v5, Shadow activo, ejecución de reglas y nuevos registros quedan **pendientes de corroboración mediante exportaciones**.
- **Alexa según operador:** modelo con 13 intents personalizados y 4 integrados; generación correcta del código de 8 dígitos/60 min asociado a un usuario específico y del archivo privado de vinculación; se reportan consultas/comandos, pero persiste inconsistencia con la vinculación efectiva y `AMAZON.FallbackIntent`, por lo que la integración completa y la segunda cuenta **No verificado**.
- **Dashboard según operador:** filtros por Thing/fechas, estado del líquido, cantidad de activaciones, origen voz/Edge, actualización automática, descarga de registros y visualización de datos reales; procedencia e indicadores cuantitativos **pendientes de corroborar con la exportación correspondiente**.
- **Mediciones temporales (`F01–F08`, 10 repeticiones con media y máximo):** **No verificado**.
- **Integridad de almacenamiento por `messageId` y sesión ≥ 30 min:** **No verificado**.
- **Indicadores reales obtenidos en Reporte 01 (Reposición), Reporte 02 (Operación/Uso) y Calidad:** **No verificado** hasta corroborar procedencia/cifras con la exportación (el archivo [snapshot.json](../../reports/web/data/snapshot.json) existente contiene únicamente dos registros v4 sin reloj de la consulta previa etiquetados como `unverified`, y las exportaciones de la Práctica 4 corresponden a noviembre con servomotor y TTL expirado).

### 5.3 Análisis crítico

1. **Decisión Edge vs Nube:** ejecutar la máquina de estados de `DcMotor`, el filtro de `LevelIndicator` y el disparo por flanco PIR en el ESP32 elimina la dependencia de conectividad para el funcionamiento básico, aunque mantiene la limitación de que las operaciones síncronas MQTT/TLS en `idle` pueden introducir latencia en la detección de flancos PIR si AWS no responde.
2. **Límites del diseño de datos y cola:** la cola RAM acotada a 32 elementos preserva telemetría ante cortes breves sin desgaste de flash, pero un corte prolongado descarta nuevos registros (`droppedRecords`) y un reinicio físico borra los mensajes aún no publicados; además, el `ACK` de `/update/accepted` confirma recepción en el Shadow, no persistencia efectiva en DynamoDB.
3. **Límites de interpretación en reportes y circuito:** el nivel capacitivo es binario y puntual; la cuenta de pulsos `powered → recovering` refleja órdenes aplicadas en software y no volumen dispensado; y el cableado de `ENA` directo a `GPIO18` sin resistencia pull-down externa de 10 kΩ impone energizar la potencia del motor únicamente después de iniciar el ESP32.
4. **Límite de la evidencia operativa actual:** la confirmación cualitativa del pulso/recuperación y el funcionamiento observado de Alexa/dashboard acreditan operación percibida por el operador, pero sin registros instrumentales, exportaciones ni capturas adjuntas no permiten declarar RNF, integridad, despliegue v5 ni integración Alexa completa.

---

## 6. Atención de observaciones de la Práctica 4 (RF19)

El seguimiento completo de las **15 observaciones (`O01–O15`)** de la revisión de la Práctica 4 se mantiene en [observaciones.md](observaciones.md). La tabla siguiente resume cada observación, la acción correctiva y su estado actual.

| ID | Observación original del docente | Acción correctiva / justificación | Evidencia verificable | Estado actual |
|---|---|---|---|---|
| **O01** | RNF declarados como APROBADO sin medición suficiente | Eliminado estado ficticio; se exige ≥10 repeticiones con media/máximo vía `analyze_measurements.py` | Tests Python (`test_reports.py`); observaciones físicas cualitativas del operador, sin mediciones repetidas | Implementado en herramientas; RNF experimentales **No verificado** |
| **O02** | Decisiones Edge vs Nube poco analizadas | Justificación Edge/Nube documentada; análisis históricos en dashboard (antigüedad, nivel bajo ≥48 h, uso por origen) | `node --test tests/test_dashboard.mjs` (12/12); operador confirma dashboard (filtros, origen voz/Edge, datos reales), cifras pendientes de exportación | Implementado y probado en software; indicadores físicos por corroborar |
| **O03** | Thing enumerado en slot de Alexa e IAM | Vinculación por código de 8 dígitos (`VincularCodigoIntent`), `pair#<sha256>`, verificación de cuenta y `ALLOW_LEGACY_BINDING=false` | `test_pairing.py` (6/6), modelo 13+4 intents y generación de código/usuario/archivo privado según operador; vinculación efectiva con inconsistencia/Fallback y 2 cuentas pendientes | Implementado y cubierto por tests; integración Alexa **No verificado** |
| **O04** | Texto generado con IA sin depuración | Separado borrador (`informe-borrador.md`); revisión humana obligatoria de portada, autoría y coherencia | Checklist de [faltantes.md](../../faltantes.md); `tests/browser_dashboard.py` aprobado | En curso (borrador completo; cierre humano final pendiente) |
| **O05** | Configuración AWS sin capturas ni exportaciones actuales | Políticas reales recuperadas y sanitizadas (IoT, rol Alexa, invocación Alexa, lectura reportes); consultas recientes reportan Thing/tablas existentes y región `us-east-2` | Exportación sanitizada v4 (6–7 dic); consultas recientes del operador sin exportaciones adjuntas; discrepancia `us-east-1`/`us-east-2`, permisos de despliegue/escritura y capturas v5 pendientes | Parcial (políticas v4 y consultas recientes; corroboración v5 pendiente) |
| **O06** | Adaptación de la skill poco explicada | Documentados intents, slots, frases, validaciones de frescura (180 s), lectura de `reported` y escritura en `desired` | 78 pruebas Python aprobadas | **Resuelto y verificado** |
| **O07** | IDs entre serial y CSV de DynamoDB no coincidían | Exportación paginada por ventana exacta y cotejo 1 a 1 por intersección de `messageId` | `test_evidence.py` aprobado; operador reporta dashboard con datos reales, cotejo serial/exportación física pendiente | Implementado en herramientas; integridad por ID **No verificado** |
| **O08** | Latencia pre-PutItem confundida con visibilidad real | Implementado `observe_storage.py` con sondeo consistente externo (`latencyUpperBoundMs`) | `test_evidence.py` y `smoke-result.json` (4394 ms sintético v4); faltan 10 muestras físicas v5 | Implementado en herramientas; 10 mediciones físicas **No verificado** |
| **O09** | Log de 12 min 9 s presentado como prueba de 15 min | Definido ensayo F06 con duración mínima ≥30 min continuos con serial completo y exportación coincidente | Especificado en F06; operador reporta sin reinicios durante las pruebas realizadas (duración no especificada), ensayo ≥30 min pendiente | Pendiente de ejecución física (≥30 min) **No verificado** |
| **O10** | Latencia de voz y reconexión no cronometradas; orden offline sin demostrar | Definidos casos F02 y F05 con ≥10 repeticiones cronometradas (`voice_to_motor`, `reconnection`) y prueba de `desired` offline | Operación local sin internet observada por operador; latencias cronometradas y `desired` offline pendientes | Pendiente de medición física/Alexa **No verificado** |
| **O11** | No se evidenció un segundo usuario real | Agregados tests de aislamiento multiusuario por código/cuenta y definido F02 con dos cuentas Alexa reales | Tests locales aprobados; código asociado a un usuario específico según operador, segunda cuenta real pendiente | Cubierto en tests locales; 2 cuentas reales **No verificado** |
| **O12** | Mismo archivo de video enlazado como dos evidencias distintas | Implementado `index_evidence.py` con SHA-256 y detección automática de duplicados; indexado ejecutado (5 archivos, 0 duplicados) | `.local/evidence-p4-index.json`, `.local/evidence-final-index.json`, `test_report_server.py` OK | **Resuelto y verificado** |
| **O13** | Recomendaciones y análisis crítico insuficientes | Incorporados límites técnicos reales (cola RAM 32, reloj desconocido, sensor binario, ausencia de realimentación de corriente/aerosol, ENA sin pull-down) y límite de la evidencia cualitativa actual sin instrumentos/exportaciones | Secciones de análisis crítico y recomendaciones desarrolladas; falta integrar cifras físicas medidas/exportadas | Parcial (base técnica y observaciones del operador incorporadas; faltan cifras físicas corroboradas) |
| **O14** | Informe y guías de la Práctica 3 eliminados | Restaurados byte por byte desde el commit `a30706d` sin sobrescribir ni modificar su contenido | [verificacion-local.md](../../evidencias/proyecto-final/verificacion-local.md) y verificación de existencia en repo | **Resuelto y verificado** |
| **O15** | Aporte individual no verificable en el historial de Git | Historial posterior a `a48fdb9` registra commits de los tres integrantes | Commits `e4748a9`, `cc9167b`, `cae663d`, `0ca73d5`, `fe3a534`, `69fd1d2`, `fb01f73` verificados | Parcial (aportes de desarrollo registrados; faltan commits finales de pruebas/cierre) |

En síntesis: **O06, O12 y O14** resueltos y verificados; **O01, O02, O03, O05, O07, O08, O11, O13, O15** implementados o cubiertos en código/tests, con observaciones funcionales del operador en física/portal/código/dashboard y evidencia documental, medición o corroboración remota pendiente según el caso; **O04, O09, O10** pendientes de cierre/ejecución del equipo.

---

## 7. Conclusiones

1. Se consolidó una arquitectura modular y trazable que extiende el prototipo de la Práctica 4 con portal cautivo no bloqueante (`WiFiManager 2.0.17` en tarea de núcleo 0 y reapertura USB `WIFI`), migración a motor DC mediante puente H `L298N` (`DcMotor`, contrato v5 retrocompatible con v4), vinculación por código autorizado por cuenta y reportes locales de solo lectura (`HTML/JS` + `boto3`).
2. La verificación local automatizada tras corregir `DcMotor::kPulseMs` a `500 ms` acredita coherencia estructural y lógica en software: 78 pruebas Python, 12 pruebas JS, análisis estático Ruff, validación `cfn-lint`, aserciones C++ de temporización/desbordamiento y compilación exitosa de ambos entornos ESP32 en PlatformIO (`14,7 %` RAM estática, `79,7 %` Flash). La prueba de navegador Playwright (`tests/browser_dashboard.py`) aprobó filtros, paginación, descarga, ventana vacía, manejo de error, actualización y vista móvil con datos sintéticos.
3. Sobre el prototipo físico, el operador observó directamente firmware actualizado, PIR→motor con accionamiento/retorno del atomizador, nivel/RGB sin bloqueo por nivel bajo, operación local sin internet, portal cautivo en celular con asociación/reapertura `WIFI`, generación de código de vinculación y funcionamiento del dashboard; pulso/recuperación solo cualitativos y evidencia documental pendiente. En AWS se reportan autenticación correcta, Thing `thing` y tablas existentes, sin bloqueos SCP en consultas recientes (región reciente `us-east-2`, con discrepancia frente a `us-east-1` previa por resolver); el consumo en capa gratuita se confirmó previamente en USD 0,00 para diciembre.
4. Permanecen **No verificados** y no se declaran aprobados: RNF sin ≥10 repeticiones medidas, estabilidad ≥30 min, integridad por `messageId`, persistencia WiFi tras reinicio, despliegue efectivo v5 y permisos de escritura/despliegue, estado activo del Shadow/reglas/nuevos registros, vinculación Alexa efectiva e integración completa (inconsistencia pendiente y `AMAZON.FallbackIntent`) y la segunda cuenta real. La procedencia e indicadores cuantitativos del dashboard deben corroborarse con la exportación correspondiente.

---

## 8. Recomendaciones

1. **Protección de hardware en `ENA` y diagnóstico eléctrico:** incorporar una resistencia pull-down física de `10 kΩ` en `GPIO18/ENA` (o etapa lógica habilitadora) para garantizar puente deshabilitado durante reset/arranque y medir con osciloscopio/analizador lógico la duración efectiva del pulso bajo carga del motor `RF-510-18280`.
2. **Realimentación física de dosificación:** añadir sensor de corriente en la rama de potencia o fin de carrera en el atomizador para distinguir entre pulso eléctrico ordenado y accionamiento mecánico efectivo.
3. **Cola persistente acotada:** evaluar almacenamiento circular en partición flash (LittleFS/NVS acotada) si el caso de uso requiere sobrevivir a cortes de energía sin perder eventos previos a su publicación en MQTT.
4. **Endurecimiento de permisos y alertas en nube:** retirar `logs:CreateLogGroup` comodín del rol de Lambda Alexa una vez creado el log group, y considerar reglas programadas con Amazon EventBridge + SNS para alertas proactivas de desconexión o nivel bajo prolongado previo análisis de costos.
5. **Resolución de restricción SCP para despliegue v5:** solicitar a la administración de la organización AWS (`<ORG_ID>`) que levante o ajuste el SCP `<SCP_ID>` para permitir operaciones `iot:*`, `dynamodb:*`, `lambda:*` y `cloudformation:*` en la cuenta `<ACCOUNT_ID>`, o proporcionar un rol con permisos efectivos para desplegar el contrato v5 y validar F04 (almacenamiento) y F08 (reportes reales).
6. **Conexión de hardware físico:** conectar el ESP32 DOIT DEVKIT V1 a un puerto USB disponible y verificar detección del dispositivo antes de cargar el firmware compilado (`DcMotor::kPulseMs = 500 ms`) y ejecutar F01–F08.

---

## 9. Anexos

- **Anexo A — Esquema eléctrico y diseño:** [circuito.svg](circuito.svg), [conexiones-circuito.md](conexiones-circuito.md), [motor-dc.md](motor-dc.md) y [diseno.md](diseno.md).
- **Anexo B — Configuraciones sanitizadas recuperadas:** [configuraciones-aws-sanitizadas.md](../../evidencias/proyecto-final/configuraciones-aws-sanitizadas.md) y [aws-configuracion-2026-12-06.json](../../evidencias/proyecto-final/aws-configuracion-2026-12-06.json).
- **Anexo C — Evidencias locales de software y compilación:** [motor-dc-verificacion.md](../../evidencias/proyecto-final/motor-dc-verificacion.md) y [verificacion-local.md](../../evidencias/proyecto-final/verificacion-local.md). *(Índice `scripts/index_evidence.py` ejecutado en esta sesión: 5 archivos en `evidencias/proyecto-final/`, 0 grupos duplicados; manifiesto en `.local/evidence-final-index.json`.)*
- **Anexo D — Evidencias físicas, capturas Alexa, AWS v5, dashboard real y tablas de ≥10 mediciones (`F01–F08`):** **Pendiente documental (No verificado experimental)** — las observaciones funcionales del operador sobre prototipo, portal/WiFi, generación de código, AWS, Alexa y dashboard están incorporadas en el texto (§3–§7), pero restan adjuntar en `evidencias/proyecto-final/` y enlazar aquí: capturas/video/serial de la corrida física, exportaciones DynamoDB/Shadow que corroboren despliegue v5, registros, procedencia e indicadores del dashboard, y tablas de ≥10 mediciones con ensayo ≥30 min e integridad por `messageId`.
- **Anexo E — Impedimentos y discrepancias remotas:** SCP documentado previamente que denegaba `iot:*`, `dynamodb:*`, `lambda:*` y `cloudformation:*`, frente a consultas recientes sin bloqueos SCP observados; alcance/permisos de despliegue y escritura **No verificados**; discrepancia de región `us-east-2` (reciente) vs `us-east-1` (previa) por resolver; despliegue efectivo v5 no confirmado; consumo verificado previamente en USD 0,00.
