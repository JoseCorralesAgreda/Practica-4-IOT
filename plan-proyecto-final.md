# Plan de cierre del Proyecto Final: ambientador inteligente

Actualización del 9 de diciembre: [sustitución por motor DC y contrato v5](docs/proyecto-final/motor-dc.md). Esta revisión está preparada localmente, sin despliegue. Las descripciones y verificaciones anteriores del servo se conservan como antecedentes y no certifican el nuevo montaje.

Fecha de revisión: 5 de diciembre de 2026. Entrega exigida: 10 de diciembre de 2026, 17:45.

Este documento conserva la propuesta inicial de trabajo y diseño, no es el informe final ni una certificación de funcionamiento. Se elaboró a partir de `Proyecto_final.md` leído en el espacio de trabajo anterior. Se conserva el alcance de [AGENTS.md](AGENTS.md) y la continuidad de [Práctica_4.md](Práctica_4.md).

**Actualización de implementación:** el grupo confirmó esta copia como la versión entregada P4 y autorizó tres commits. El estado vigente está en [configuración](docs/proyecto-final/configuracion.md), [contratos](docs/proyecto-final/contratos.md), [pruebas](docs/proyecto-final/pruebas.md) y [observaciones docentes](docs/proyecto-final/observaciones.md). Se mantiene el hardware y la reapertura del portal se realiza por USB (`WIFI`), sin añadir pulsador. El diagnóstico y calendario siguientes son históricos del plan, no resultados actuales.

## 1. Diagnóstico y prioridad

**El proyecto dispone de una base implementada de la Práctica 4, pero todavía no acredita un sistema final completo.** Faltan principalmente WiFiManager, los reportes operativos con datos físicos, el flujo automatizado de lectura, las mediciones integradas y el cierre de observaciones, montaje y defensa.

| Área | Evidencia local revisada | Brecha para completar |
|---|---|---|
| Firmware | `Ambientador`, `LevelIndicator`, `TelemetryQueue`; servo por estados, PIR, nivel y RGB, persistencia y Shadow | `Ambientador::begin()` usa `WiFi.begin(WIFI_SSID, WIFI_PASSWORD)`; no hay WiFiManager ni reapertura del portal |
| Alexa | Backend, modelo es-ES y tests; vínculo por usuario, consultas, activación, modo e intervalo | Importación/build/Test del modelo y comandos sobre la versión física final sin acreditar; revisar sincronía del backend remoto con el ajuste local rojo/5 s |
| Histórico | Lambda de almacenamiento, SQL, plantilla, IDs y deduplicación | Evidencia del 23/11 acredita un recorrido sintético; faltan muestras físicas y verificación de la configuración efectiva actual |
| Reportes | [Mockups](docs/practica4/reportes.html) con filtros ilustrativos y datos ficticios | Implementar filtros, consultas, agregaciones, actualización y capturas reales |
| Herramientas de evidencia | `observe_storage.py` y `analyze_evidence.py` | No son un dashboard ni un flujo completo RF18; extender mediciones y trazabilidad por registro |
| Validación | [Estado P4](evidencias/practica4/estado.md) registra 43 tests y compilación anteriores | M01–M06 siguen pendientes en el diagnóstico original; repetir pruebas sobre la versión final. Los resultados anteriores no se ejecutaron nuevamente durante esa revisión |
| Construcción | Esquema P4 y fotografías históricas del ESP32/servo | No hay evidencia suficiente de carcasa/soporte final, nivel/RGB calibrados y montaje completo estable |
| RF19 | No se identificó una tabla de observaciones docentes en los archivos revisados | Obtener la devolución real; no sustituirla por hallazgos de esta revisión |
| Informe y defensa | Informe P3 y documentación de estudio P4 | Preparar evidencia nueva, defensa de todos los módulos y después un informe final propio |

Prioridad P0: confirmar hardware y observaciones, implementar RF16–RF18 y probar el recorrido físico completo. P1: cerrar mediciones, permisos, montaje y trazabilidad. P2: pulir presentación visual. La defensa representa 40 %: su preparación debe comenzar desde el primer día.

## 2. Decisiones pendientes antes de implementar

Estas dudas se comunican ahora para evitar convertir propuestas en conexiones o requisitos supuestamente confirmados:

1. Obtener las observaciones exactas de la revisión P4 y saber cuáles ya se atendieron.
2. Confirmar placa, disponibilidad de un pulsador, GPIO libre y montaje efectivo del XKC-Y23A-NPN, fuente, recipiente y servo. No se asigna un pin nuevo sin revisar placa y cableado.
3. Confirmar que el equipo de demostración puede ejecutar Python y un servidor local; se propone un dashboard web local con exportador de solo lectura.
4. Confirmar acceso al ESP32, Alexa Developer Console y usuarios de prueba. Un segundo dispositivo físico no es obligatorio para el caso de uso; la evidencia multiusuario debe declarar exactamente qué cuentas y Things se probaron.
5. Confirmar el intervalo de operación real y la calibración mecánica. Los 5 s actuales son de depuración; no representan una recomendación de consumo. Los ángulos 0/180 y fases de 700 ms existentes requieren validación con el mecanismo.

No se necesita añadir un ultrasónico, otro actuador ni control automático en nube para cumplir la consigna. Un ESP32 con PIR, nivel, servo y RGB resuelve el caso de uso; la decisión Edge conserva respuesta local sin Internet. Se mantendrá el origen `voz`/`edge`; no se inventarán eventos `nube`.

## 3. Matriz de requisitos y aceptación

RF1–RF9 se recuperan del informe previo y de la trazabilidad P4; contrastar su redacción con la consigna original P3 si vuelve a estar disponible. RF15 queda reemplazado por RF17, no se presenta como un requisito adicional independiente.

| RF | Cambio o cierre requerido | Evidencia de aceptación |
|---|---|---|
| 1: capturar sensores | Calibrar PIR/nivel y verificar sin interferencia del servo | Registro físico de estados, condiciones y errores |
| 2: reportar sensores/actuadores | Preservar snapshots, periodicidad y eventos | Serial, Shadow e histórico con IDs coincidentes |
| 3: aplicar delta y confirmar | Regresión tras portal, reinicio y reconexión | `desired` pendiente aplicado una vez; `reported` correspondiente |
| 4: consultas de sensores | Probar PIR y nivel en Test de Alexa | Respuestas actuales y rechazo de datos antiguos |
| 5: control por voz | Mantener escritura exclusiva en `desired` | Solicitud, aplicación física y evento `voz` correlacionados |
| 6: consultas de actuadores | Probar servo/RGB y distinguir orden de medición | Capturas Test y estado observado |
| 7: vínculo persistente | Regresión tras reinicio y nueva sesión | Vínculo conservado y resuelto por usuario |
| 8: resolución multiusuario | Probar cuentas diferentes sin Thing fijo en código | Aislamiento de vínculos; alcance físico explícito |
| 9: administrar vínculo | Probar nombre inválido, cambio y desvinculación | Respuestas y cambios esperados, sin afectar otros usuarios |
| 10: regla IoT | Verificar regla y permiso de invocación efectivos | Publicación física dispara almacenamiento |
| 11: validación/almacenamiento | Mantener rechazo de inválidos y deduplicación | Query y pruebas negativas etiquetadas como tales |
| 12: eventos con origen | Contabilizar transiciones y ciclos correctamente | Eventos servo/RGB reales con origen |
| 13: automatización | PIR/intervalo y aviso de nivel en Edge | Dosificación con nivel bajo, sin red y sin superposición |
| 14: modo/parámetros | Consultar y modificar mediante Alexa/Shadow | Persistencia y confirmación del valor aplicado |
| 15 → 17 | Migrar los dos mockups a reportes funcionales | Ya no se acepta una pantalla ficticia como entrega final |
| 16: portal | Añadir WiFiManager y reapertura local | Configuración sin reprogramar, persistencia y recuperación |
| 17: reportes | Implementar reposición, uso y calidad; Thing/fechas | Filtros funcionales y datos físicos, incluidos los de la demo |
| 18: flujo de datos | Exportador paginado, contrato y actualización | Ejecución reproducible, permisos de lectura y latencia medida |
| 19: observaciones | Registrar y resolver devolución docente | Observación → acción/justificación → commit/prueba |

## 4. Arquitectura final propuesta

```mermaid
flowchart LR
  Persona[Usuario local] --> Portal[WiFiManager: SSID y contraseña]
  Portal --> Red[NetworkManager en ESP32]
  PIR[PIR] --> Control[Ambientador: control Edge]
  Nivel[XKC-Y23A-NPN] --> Control
  Control --> Servo[Servo del atomizador]
  Control --> RGB[RGB: verde o rojo]
  Red --- Control
  Control -->|reported, MQTT TLS| Shadow[Device Shadow]
  Shadow -->|desired y delta| Control
  Alexa[Alexa Test] --> Skill[Lambda skill]
  Skill --> Vinculos[(Vinculaciones por usuario)]
  Skill -->|consulta reported / modifica desired| Shadow
  Shadow --> Regla[IoT Rule]
  Regla --> Guardado[Lambda almacenamiento]
  Guardado --> Historia[(DynamoDB histórico)]
  Historia -->|Query de solo lectura| Exportador[Exportador Python local]
  Exportador --> Snapshot[JSON normalizado y manifiesto]
  Snapshot --> Dashboard[Dashboard local en navegador]
```

El navegador no recibe credenciales ni accede al Shadow. No se propone API Gateway, alojamiento público ni otra infraestructura adicional. El equipo local tendrá una identidad de lectura limitada a la tabla histórica y Things permitidos. Se conserva el esquema 4 y la identidad de mensajes si no cambia el contrato; no se renumeran solo por llamarse Proyecto Final.

## 5. Diseño del portal y del firmware

### 5.1 Responsabilidades y estados

Agregar `NetworkManager.h/.cpp`: dueño de WiFiManager, plazos de asociación, portal y detección del pulsador. `Ambientador` conserva sensores, actuadores y coordinación MQTT; `LevelIndicator` y `TelemetryQueue` mantienen sus responsabilidades.

```mermaid
classDiagram
  class NetworkManager {
    +begin()
    +tick(now)
    +connected() bool
    +portalActive() bool
    +requestPortal()
  }
  class Ambientador {
    +begin()
    +tick()
    -updateServo(now)
    -connect(now)
    -applyDesired(desired)
  }
  Ambientador *-- NetworkManager
  Ambientador *-- LevelIndicator
  Ambientador *-- TelemetryQueue
  NetworkManager *-- WiFiManager
```

```mermaid
stateDiagram-v2
  [*] --> Inicio
  Inicio --> Portal: Sin credenciales o pulsador mantenido
  Inicio --> Asociando: Credenciales guardadas
  Asociando --> Conectado: WiFi disponible
  Asociando --> Portal: Plazo agotado
  Portal --> Asociando: Usuario guarda red
  Asociando --> Portal: Contraseña incorrecta
  Conectado --> Reconectando: Red perdida
  Reconectando --> Conectado: Red recuperada
  Reconectando --> Portal: Plazo agotado
  Conectado --> Portal: Solicitud local de reapertura
  Portal --> LocalSinRed: Tiempo máximo de portal
  LocalSinRed --> Asociando: Reintento programado
  LocalSinRed --> Portal: Solicitud local
```

Valores iniciales propuestos, pendientes de ensayo: pulsación de 3 s, antirrebote de 50 ms, asociación de 30 s, portal de 180 s y reintento espaciado de 30 s. El plazo de reconexión a Shadow se mide por separado; el tiempo humano de escribir una contraseña no se mezcla con el tiempo técnico de asociación.

Usar modo no bloqueante de WiFiManager, con objeto de vida permanente y procesamiento periódico. Fijar una versión comprobada con la plataforma ESP32 actual. El proyecto documenta esta modalidad y la necesidad de llamar a `process()` en su [documentación oficial](https://github.com/tzapu/WiFiManager). Verificar por compilación y medición, no asumir que toda operación de red queda libre de bloqueos.

Separar la reapertura de la eliminación de credenciales: abrir el portal no debe borrar certificados, vínculo, `activationId`, modo ni intervalo. Las credenciales WiFi nuevas persisten en el almacenamiento del dispositivo. Retirar la dependencia de `WIFI_SSID/WIFI_PASSWORD` del código y actualizar únicamente la plantilla; **no sobrescribir `secrets.h`**. Certificados, endpoint y Thing siguen locales; no se solicitan por el portal.

La máquina de actuadores debe seguir avanzando mientras se configura WiFi. Revisar el `delay(5)` actual y el procesamiento HTTP/DNS/MQTT para que no introduzcan esperas en las fases del servo. Medir la reconexión TLS síncrona existente; si viola el objetivo Edge, desacoplar transporte del control mediante una tarea y una cola con dueño único del cliente MQTT, sin acceso concurrente al servo o al Shadow. No emprender esa refactorización sin evidencia del problema.

### 5.2 Interfaz propuesta

```text
AMBIENTADOR · CONFIGURACIÓN DE RED
Estado: sin conexión / conectando / conectado
Red WiFi       [seleccionar o introducir SSID]
Contraseña     [••••••••••••••••] [mostrar]
[Guardar y conectar]    [Salir]
Mensaje: No se pudo conectar. Revise la red y vuelva a intentar.
```

AP con nombre reconocible y contraseña local por dispositivo, nunca incluida en fotos publicables. Cerrar AP/portal al conectar o vencer el plazo. Documentar cómo abrirlo, acceder si no aparece automáticamente y cambiar de red. El RGB conserva exclusivamente el significado de nivel; no reutilizar rojo/verde como señal de conectividad.

## 6. Diseño de reportes y acceso a datos

### 6.1 Herramienta y contrato de extracción

Propuesta: HTML/CSS/JavaScript local, gráficos SVG y exportador Python con boto3. Reutiliza el estilo y los dos reportes del mockup, permite versionar todo y evita contratar una plataforma de visualización. El acceso DynamoDB sigue consumiendo recursos: su gratuidad requiere verificar la cuenta, no se deduce de usar HTML.

Componentes nuevos:

- `reports/repository.py`: Query, paginación, límites de consumo y normalización de tipos DynamoDB.
- `reports/metrics.py`: funciones puras de indicadores y calidad.
- `scripts/export_reports.py`: argumentos, validación, actualización programada y escritura atómica.
- `reports/web/index.html`, `app.js`, `styles.css`: filtros, tarjetas, gráficas y tabla.
- `infra/reports-read-policy.template.json` y `reports/config.example.json`: permisos y configuración ficticia.

Entrada: tabla, región, Things autorizados, inicio/fin con zona horaria, ruta de salida y modo de actualización. Validar rango, nombre y autorización; límite inicial de consulta de siete días, límites explícitos de páginas/filas y duración. No presentar una extracción truncada como completa.

Consulta base: PK `thingName` exacta; SK entre `inicioMs#` y `finMs#~`, con milisegundos de 13 dígitos. Consultar todo el intervalo y deduplicar por `(thingName, messageId)`. Recorrer `LastEvaluatedKey`, incluso cuando una página filtrada esté vacía, como especifica [DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.Pagination.html). No usar Scan ni añadir índices. Excluir TTL vencido de la vista operativa y consultar registros de reloj desconocido por el prefijo de fecha cero en un apartado de calidad.

Para una actualización fiable con la escala académica, volver a consultar la ventana acotada, en lugar de avanzar solo por `observedAtMs`: la cola puede insertar tarde eventos antiguos. Si la ventana no cabe en el presupuesto de lectura, reducirla y declararlo; conservar exportaciones completas de ensayos como archivos históricos antes del TTL.

Salida JSON: `exportVersion`, `generatedAtMs`, `sourceTableAlias`, `things`, `rangeStartMs`, `rangeEndMs`, `timezone`, `complete`, `warnings`, `records` y manifiesto de procedencia de la sesión física. Sin userId de Alexa, credenciales, certificados ni `activationId`. El esquema actual no identifica por sí solo datos sintéticos: asociar los IDs/ventanas al registro serial del ensayo y separar fixtures.

Actualizar el archivo mediante reemplazo atómico solo al terminar una extracción válida. Ante error conservar la última versión, mostrar fecha y advertencia; nunca convertir el fallo de consulta en “cero ciclos”. Servir únicamente la carpeta del dashboard, ligada a localhost, no la raíz del repositorio. Usar escape de textos y no inyectar contenido del histórico como HTML.

### 6.2 Actualización, permisos y costos

Propuesta inicial para demo: extracción cada 30 s, navegador lee el JSON cada 5 s y meta de actualidad máxima de 45 s desde visibilidad en DynamoDB hasta visualización. Son objetivos por verificar, no garantías. Fuera de sesiones activas, extracción manual para no mantener sondeos innecesarios.

IAM del lector: solo `dynamodb:Query` sobre el ARN exacto del histórico; restringir claves de partición a Things autorizados cuando corresponda. Sin permisos de escritura, Shadow, Scan ni acceso a vinculaciones. Usar la cadena de credenciales local del SDK con credenciales temporales; nada de claves en JavaScript, JSON generado o argumentos del proceso.

Ampliar `estimate_usage.py` para modelar páginas y bytes leídos por intervalo, duración de sesión, número de Things, lecturas consistentes de ensayos, mensajes, eventos y reintentos. Registrar capacidad consumida si se habilita en Query. Verificar elegibilidad y consumo actuales antes de ejecutar acceso AWS, provisionar o activar recursos; la comprobación del 23/11 no certifica diciembre. Si no puede verificarse, terminar código y pruebas locales y dejar la integración remota bloqueada con causa explícita. No asumir que una alerta presupuestaria impide cargos.

### 6.3 Pantalla e indicadores

```text
AMBIENTADOR · REPOSICIÓN Y USO
Thing [selector]  Desde [fecha/hora]  Hasta [fecha/hora]  [Aplicar]
Zona: America/La_Paz   Datos actualizados: ...   Estado: completo/antiguo/error

[Nivel: suficiente/bajo/sin datos] [Antigüedad] [Descensos verde → rojo]
Cronología de nivel ─── verde ─── rojo ─── sin datos ───
Decisión: revisar reposición si la lectura reciente indica nivel bajo.

[Ciclos terminados] [Por voz] [Por Edge] [Modo e intervalo aplicados]
Barras por hora/día y origen | Tabla de eventos y hora local
Decisión: comparar uso y ajustar el intervalo por Alexa.

CALIDAD: reloj desconocido | huecos | descartes | cobertura | extracción parcial
[Descargar datos filtrados]   [Ver procedencia y límites]
```

El nivel actual debe consultarse y rotularse aparte del “último nivel del período” cuando el usuario selecciona fechas históricas. La interfaz nunca presenta un registro antiguo como estado actual. Selector Thing generado desde configuración autorizada, no mediante Scan de tablas; todos los gráficos y exportaciones obedecen los mismos filtros.

| Indicador | Cálculo y campos | Decisión y límite |
|---|---|---|
| Nivel y antigüedad | Último registro válido, `levelReady`, `clockKnown`, `lowLevel`, `observedAtMs`; antiguo si supera 180 s | Reponer/revisar; nivel binario, no porcentaje |
| Descensos de nivel | Eventos RGB `green → red`, IDs únicos | Avisos durante uso; `off → red` se muestra como arranque |
| Retorno a suficiente | Eventos `red → green` | Posible reposición, no prueba de recarga ni volumen |
| Ciclos terminados por origen | Eventos servo `returning → idle`, agrupar `origin` y hora/día | Evaluar frecuencia; no contar las tres fases ni sumar `cyclesSinceBoot` |
| Modo e intervalo | Último `automatic` y `cooldownSeconds` del período y su fecha | Confirmar configuración aplicada, no deseada |
| Calidad | Registros sin hora, huecos, extracción parcial y `droppedRecords` por arranque | Mostrar si la comparación es confiable; no sumar repetidamente contadores acumulados |

No calcular mililitros, ocupación de personas ni duración exacta de nivel bajo a partir de estos datos. Una cronología puede unir estados solo dentro de un umbral de continuidad declarado; después muestra un hueco. Los ciclos reflejan fases aplicadas por software, no cantidad de aerosol realmente liberada. Datos desconocidos se presentan como tales, no como cero.

```mermaid
sequenceDiagram
  participant P as Prototipo físico
  participant S as Shadow y regla
  participant L as Lambda almacenamiento
  participant D as DynamoDB
  participant E as Exportador local
  participant R as Dashboard
  P->>S: reported con messageId y tiempos
  S->>L: Evento validable
  L->>D: PutItem condicional
  E->>D: Query de Thing e intervalo, paginada
  D-->>E: Registros y cursor
  E->>E: Validar, deduplicar, calcular y guardar snapshot
  R->>E: Leer JSON local actualizado
  R->>R: Filtrar y dibujar; registrar aparición de messageId
```

## 7. Diseño físico y eléctrico por completar

```text
VISTA FRONTAL PROPUESTA               INTERIOR PROPUESTO
┌─────────────────────────────┐      ┌────────────────────────────┐
│ PIR libre de obstáculos     │      │ ESP32 fijo sobre separadores│
│ RGB visible: NIVEL          │      │ Canal de cables y conectores│
│                             │      │ Electrónica separada de     │
│ Depósito sujeto             │      │ líquido y trayectoria de    │
│ Sensor a altura marcada     │      │ pulverización               │
│ Servo y soporte ajustable   │      │ Alimentación con alivio     │
│ Salida del atomizador libre │      │ de tensión y acceso USB     │
│ [CONFIGURAR WIFI] accesible │      │ Acceso a mantenimiento      │
└─────────────────────────────┘      └────────────────────────────┘
```

Usar base firme o carcasa con depósito desmontable y soporte del servo que no cargue el eje lateralmente. Fijar cables, cubrir uniones expuestas, rotular conexiones y dejar acceso al pulsador/USB. Elegir dimensiones después de medir los componentes. La carcasa debe representar un ambientador y permitir comprobar el funcionamiento en la demo.

| Elemento | Base existente / propuesta | Cierre obligatorio |
|---|---|---|
| PIR | Señal GPIO27 en código | Confirmar alimentación, niveles y campo de detección reales |
| Servo | Señal GPIO18; fuente externa según esquema P4 | Medir alimentación durante movimiento, calibrar recorrido sin forzar mecanismo |
| Nivel | GPIO26 con `INPUT_PULLUP` en diseño P4 | Confirmar salida del ejemplar y tensión admisible antes de conectar; el pull-up no adapta 5 V |
| RGB común cátodo | GPIO21/22/23 y resistencias según esquema | Comprobar patas, resistencia de cada canal y rojo/verde; conservar aviso sin bloqueo |
| Pulsador de portal | Contacto a masa y entrada compatible con pull-up, propuesta | Elegir GPIO libre apto tras revisar placa, arranque y esquema; documentar antirrebote |
| Fuente y masas | Masas de señales comunes conforme al montaje validado | No unir positivos de fuentes independientes; no alimentar servo desde GPIO/3V3; cargas ≤12 V DC |

Actualizar `circuito.svg` o crear una versión final con el pin confirmado, referencias, alimentación, resistencias y conectores reales. Verificar compatibilidad del recipiente y fragancia con el sensor; no inferirla del nombre del módulo. Fotografiar vista general, fijación, cableado, depósito/sensor, accionamiento y pulsador. Las fotos antiguas se conservan como históricas.

## 8. Validación acotada, repetible y trazable

Mantener ocho escenarios integrados, ampliando M01–M06 con portal y reportes. **Toda medición de tiempo se repite al menos diez veces, con media y máximo.** Corregir las instrucciones anteriores de cinco repeticiones y la ventana de estabilidad de 15 minutos para la versión final. Una sesión continua de estabilidad dura al menos 30 min; esta duración es un ensayo de resistencia, no una única muestra aceptable de latencia.

| Ensayo final | Cobertura | Evidencias |
|---|---|---|
| F01: sensores/montaje | PIR, nivel suficiente/bajo, RGB, funcionamiento simultáneo con servo | Tabla de cambios/errores, fotos y serial |
| F02: Alexa y usuarios | Vincular/cambiar/desvincular; consultas; activación; modo/intervalo; inválidos y datos antiguos | Test de consola, vínculo y Shadow anonimizados; diez latencias voz→movimiento |
| F03: reglas Edge | Flanco PIR, intervalo, modo manual/automático, voz durante automático, nivel bajo sin bloqueo | Diez mediciones por regla/condición temporal; sin ciclos superpuestos |
| F04: almacenamiento | IDs físicos, duplicados, inválidos, latencia visible | PUBLISH, ACK, Query completo; al menos diez eventos temporizados |
| F05: caída/reconexión | WiFi perdido, AWS inaccesible, desired pendiente, reinicio y desborde de cola | Tiempos y pérdidas explícitas; diez reconexiones para medir su latencia |
| F06: estabilidad y costo | Sistema completo ≥30 min sin reinicios/bloqueos | Serial continuo, datos de esa sesión visibles en dashboard, consumo antes/después |
| F07: portal | Sin credenciales, red nueva, error de contraseña, red ausente, persistencia y reapertura sin flashear | Vídeo y diez mediciones por condición temporal declarada; continuidad Edge |
| F08: reportes | Thing/fechas, límites, ausencia de datos, TTL, paginación, errores, actualización de evento en vivo | Capturas reales, JSON y diez medidas almacenamiento→pantalla |

Objetivos heredados a volver a verificar: reporte periódico ≤65 s; voz→motor ≤5 s; almacenamiento visible ≤5 s; respuesta PIR Edge ≤100 ms; nivel→RGB ≤1,2 s; fases servo 700 ms con tolerancia +100 ms; reconexión ≤30 s. Objetivos nuevos propuestos: asociación automática de red válida ≤30 s, configuración completa por operador ≤120 s, actualidad del dashboard ≤45 s. Registrar por separado condiciones normales, WiFi apagado y AWS inaccesible; un resultado fallido exige corrección o revisión justificada del objetivo antes del cierre, no cambio retroactivo para aparentar aprobación.

Integridad: objetivo ≥99 % de IDs únicos publicados en una ventana física estable de al menos 30 min; presentar también números absolutos, faltantes, duplicados y descartes. Comparar conjuntos por `(thingName, messageId)` y esperar drenaje con plazo declarado. Una integridad alta de publicados no demuestra ausencia de pérdidas antes de publicar: auditar `QUEUE_DROP`, reinicios y registros pendientes.

Formato propuesto de mediciones: `testId,run,thingAlias,firmwareCommit,condition,messageId,startUtc,endUtc,durationMs,result,evidencePath`. Resumen por condición: cantidad válida, media, máximo, errores y exclusiones justificadas. Con menos de diez observaciones temporales válidas, marcar “No verificado”.

Para actualidad, registrar primera visibilidad por lectura consistente y primera aparición del mismo ID en el dashboard. Esa diferencia es una aproximación por sondeo; reportar resolución y error de reloj. Para demostrar una cota conservadora desde almacenamiento, usar también la última lectura consistente que aún no contenía el ID: pantalla menos ese instante acota el retraso por arriba, sujeto a sincronización. `storedAtMs` se genera antes de PutItem: no equivale a confirmación de escritura ni sirve solo para certificar el límite.

Pruebas automáticas pertinentes: conservar backend/almacenamiento; añadir paginación con páginas vacías, inserciones tardías, duplicados, límites de fechas y zona horaria, TTL, reloj desconocido, filtros multi-Thing, extracción incompleta y conteo de un ciclo completo. Verificar contrato con fixtures explícitamente sintéticos, sin presentarlos como evidencia física. Compilar firmware con WiFiManager; medir memoria disponible con portal y TLS en placa. Ejecutar Ruff y pruebas Python pertinentes. Probar el dashboard en navegador, incluida ausencia de credenciales y actualización real.

## 9. Observaciones, documentación y rúbrica

Crear `docs/proyecto-final/observaciones.md` con esta estructura; hasta recibir la devolución, indicar “Observaciones docentes no recibidas”. Los hallazgos propios van en una tabla separada.

| ID | Observación docente literal y fuente | Acción o justificación | Responsable real | Commit/prueba | Estado |
|---|---|---|---|---|---|
| Por recibir | No inventar observaciones | Obtener devolución | Por asignar | Pendiente | No verificado |

| Componente de rúbrica | Trabajo para aspirar al nivel máximo | Condición de cierre |
|---|---|---|
| Informe: requerimientos/diseño, 0–4 | Matriz RF1–RF19, RNF, bloques, arquitectura, circuito, clases, secuencias, control, estados de red, Shadow, SQL, modelo de datos, Alexa e indicadores/decisiones | Cada diagrama corresponde al código y montaje final; todos los requisitos tienen evidencia |
| Informe: implementación, 0–4 | Código POO, Python organizado, reportes, permisos mínimos, configuraciones y RF19 | Reproducción documentada y sin secretos |
| Informe: pruebas, 0–4 | F01–F08, diez repeticiones temporales, IDs y evidencia física | Resultados reproducibles y fallos analizados |
| Informe: resultados, 0–4 | Indicadores reales, conclusiones sustentadas, límites y recomendaciones | Cifras rastreables al dataset y al ensayo |
| Demo, 20 % | Portal en vivo → Alexa → Shadow → mecanismo → DynamoDB → dashboard; caída y recuperación | Datos de la propia demo aparecen y se explica una decisión |
| Construcción, 20 % | Base/carcasa, fijación, cables, alimentación y acceso local | Montaje terminado, seguro y representativo |
| Defensa individual, 40 % | Todos explican cualquier módulo y justifican decisiones y mediciones | Ensayo individual cruzado y aportes auténticos en commits |

El informe vale 20 %: cuatro criterios con máximo de 16 puntos en conjunto. No asignar una nota prevista únicamente por completar archivos.

Preparar el informe final **solo después de culminar implementación y validación**, en `docs/proyecto-final/informe.md`, con las nueve secciones exigidas: caso/requisitos; análisis/diseño; implementación; pruebas; resultados; atención de observaciones; conclusiones; recomendaciones; anexos. Mantener `docs/informe.md` y evidencias P3, así como documentación histórica P4. No generar ahora un informe lleno de resultados pendientes.

## 10. Paquetes de trabajo y archivos

| Orden | Cambios/adiciones | Dependencia | Terminado cuando |
|---|---|---|---|
| A | Inventario físico, devolución docente, matriz final y responsables | Acceso al equipo y revisión P4 | Dudas de §2 resueltas y alcance acordado |
| B | `NetworkManager`, integración en `Ambientador`, dependencia en `platformio.ini`, plantilla y guía de portal | A | Compila y F07 pasa en placa |
| C | Exportador, repositorio, métricas, IAM de lectura y contrato JSON | A; cuenta verificada para conexión real | Query completa, paginada y acotada; pruebas locales pasan |
| D | Dashboard y exportaciones; conservar mockup histórico | C | Dos reportes reales, filtros y actualización comprobados |
| E | Montaje final, pulsador y circuito/fotos | A/B | F01/F03 sin fallos mecánicos o eléctricos |
| F | Conciliar versiones locales/remotas de Lambdas/modelo/SQL/IAM; registrar cambios autorizados | Cuenta elegible, B/E | F02/F04/F05 con objeto físico |
| G | Extender análisis de evidencias y estimador de uso; ejecutar F01–F08 | B–F | Metas medidas o incumplimientos resueltos; estabilidad ≥30 min |
| H | Guías finales, observaciones, informe y anexos; README con enlaces nuevos | G | Entrega sin marcadores pendientes ni evidencia ficticia |
| I | Ensayo de demo/defensa y entrega | H | Acceso al repositorio revisado y enlace enviado al LMS por el grupo |

Documentación nueva prevista: `docs/proyecto-final/diseno.md`, `contratos.md`, `configuracion.md`, `pruebas.md`, `observaciones.md`, `defensa.md`; evidencias nuevas en `evidencias/proyecto-final/` con índice, logs sanitizados, mediciones, consultas exportadas, capturas y fotos. Actualizar documentación junto con cada cambio, sin modificar retroactivamente resultados históricos. No hacen falta cambios funcionales en Lambda si las pruebas confirman el contrato actual; sí conciliación de versiones y correcciones que resulten necesarias.

## 11. Calendario propuesto y demostración

| Fecha | Resultado esperado |
|---|---|
| 5 diciembre | Resolver dudas, conseguir observaciones, revisar montaje y cerrar diseño/objetivos |
| 6 diciembre | Portal operativo y exportador/dashboard probados localmente; soporte físico preparado |
| 7 diciembre | Recorrido físico completo, Alexa actualizado y primer dataset real en reportes |
| 8 diciembre | F01–F08, repeticiones y sesión ≥30 min; corrección de fallos |
| 9 diciembre | Repetir solo pruebas afectadas, cerrar RF19, informe, anexos y ensayo individual |
| 10 diciembre | Comprobación final de acceso y demo; margen interno de entrega antes de las 17:45 |

Es una planificación condicionada al acceso a hardware, cuenta elegible y disponibilidad del grupo; si una dependencia falla, registrar impacto de inmediato. Asignar personas reales a los paquetes y distribuir commits con sus propias cuentas. No atribuir a un integrante código o evidencia de otros.

Guion de 20 minutos: 0–2 problema y montaje; 2–5 configurar red; 5–8 vínculo, consultas y comando Alexa; 8–10 regla automática y nivel bajo; 10–12 recuperación de red y dashboard con evento nuevo; 12–20 preguntas individuales. Las mediciones prolongadas y repetidas se muestran mediante evidencias previas, no se pretenden ejecutar enteras durante la defensa. Ensayar el guion y ajustar a la dinámica del docente.

Cada integrante debe poder explicar: diferencia desired/reported; vínculo por usuario; portal y persistencia; tensión y función de cada conexión; límites del sensor; estados del servo; SQL y deduplicación; ACK frente a almacenamiento; Query y paginación; permisos y costo; cálculo de indicadores; pérdida de cola y errores de reloj; decisiones Edge; diez repeticiones y procedencia física de datos.

## 12. Lista de cierre

- RF1–RF14 y RF16–RF19 verificados; RF15 reemplazado explícitamente por RF17.
- Prototipo configurado sin reprogramación, montaje terminado y control local estable.
- Alexa opera por usuario y exclusivamente a través de Shadow.
- Histórico y reportes contienen datos del prototipo, incluidos los nuevos de la demo.
- Pruebas temporales con diez repeticiones, media/máximo; integridad por ID y sesión ≥30 min.
- Observaciones docentes atendidas o justificadas con evidencia.
- Configuraciones sanitizadas, permisos mínimos, consumo/elegibilidad verificados y límites documentados.
- Informe final propio, anexos accesibles y autoría comprobable; no se sobrescriben prácticas anteriores.
- Cada integrante domina el sistema completo; publicación/push solo con autorización y entrega LMS a cargo del grupo.

La falta de medición se declara “No verificado”. La aprobación local de tests y compilación no sustituye ninguna de las comprobaciones físicas o remotas anteriores.
