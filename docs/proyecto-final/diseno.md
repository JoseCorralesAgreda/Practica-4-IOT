# Diseño incremental del Proyecto Final

Vigente desde el 9 de diciembre: [motor DC, circuito, temporización, contrato v5 y pruebas](motor-dc.md). Las evidencias anteriores del servo no validan este montaje.

## Red y control

```mermaid
classDiagram
  Ambientador *-- NetworkManager
  Ambientador *-- TelemetryQueue
  Ambientador *-- LevelIndicator
  NetworkManager *-- WiFiManager
  class NetworkManager {
    +begin() bool
    +tick()
    +ready() bool
    -run()
  }
```

WiFiManager vive en una tarea de red de 8192 bytes de pila, núcleo 0, prioridad 1. Esa tarea es su único propietario y usa `process()` en modo portal no bloqueante. La asociación que internamente puede esperar se mantiene fuera del loop de actuadores. `tick()` solo procesa hasta 32 caracteres USB por vuelta y comunica la solicitud mediante un booleano atómico. Un segundo booleano suspende MQTT durante el portal. No se intercambian datos de sensores entre tareas.

La lógica de motor DC no usa esperas; se retiró `delay(5)` del loop. El cliente MQTT sigue siendo propiedad exclusiva de Ambientador, con conexiones TLS solo en reposo. Esas conexiones síncronas pueden retrasar la detección de un nuevo flanco PIR: se debe medir antes de certificar el límite de 100 ms bajo fallos de AWS. El procesamiento del portal no constituye garantía de tiempo real ni de memoria dinámica suficiente: medir ambos en placa.

```mermaid
stateDiagram-v2
  [*] --> Asociacion
  Asociacion --> Portal: Sin credenciales o 30 s sin red
  Asociacion --> Conectado: Red guardada válida
  Conectado --> Portal: USB WIFI
  Conectado --> Asociacion: Red perdida
  Portal --> Conectado: Credenciales válidas guardadas
  Portal --> Portal: Corregir contraseña
  Portal --> Asociacion: Cierre o 180 s agotados
```

Durante portal y desconexión se conservan PIR, motor DC, nivel/RGB y cola RAM limitada a 32 registros. El nivel bajo nunca impide dosis. Tras recuperar WiFi se sincroniza reloj, conecta MQTT y solicita desired pendiente, conservando deduplicación por activationId. Los estados de red no se publican como mediciones del sensor y usan el contrato Shadow v5.

Se mantienen los [diagramas eléctricos, bloques y secuencias P4](../practica4/diseno.md); la única interacción local nueva es el USB existente. No se introducen conexiones ni supuestos eléctricos adicionales.

Referencia de implementación: [WiFiManager 2.0.17](https://github.com/tzapu/WiFiManager/tree/v2.0.17). La interfaz y los plazos se documentan en [configuración](configuracion.md).

## Arquitectura de datos y reportes

```mermaid
flowchart LR
  USB[USB: WIFI] --> Red[NetworkManager / portal]
  Red --- ESP[ESP32: control Edge]
  ESP -->|reported| SH[Shadow]
  SH -->|desired| ESP
  A[Alexa Test] --> L[Lambda skill]
  L --> V[(Vinculaciones y permisos por código)]
  L -->|consulta / desired| SH
  SH --> R[IoT Rule: token igual a messageId]
  R --> S[Lambda almacenamiento]
  S --> D[(DynamoDB histórico)]
  D -->|Query únicamente| E[Exportador Python local]
  E --> J[Snapshot y estado atómicos]
  J --> W[Servidor localhost de lectura]
  W --> UI[Dashboard: Thing y fechas]
```

Los contratos Shadow, reglas y circuito no cambian. Los parámetros de acceso y permisos de reportes están en [contratos](contratos.md). El diseño visual implementado y las decisiones analíticas están en [reportes](reportes.md).

```mermaid
sequenceDiagram
  actor U as Usuario autorizado
  participant A as Alexa
  participant L as Lambda skill
  participant V as Tabla vinculaciones
  participant I as IoT Core
  U->>A: Vincula con el código
  A->>L: codigo + context.System.user.userId
  L->>V: GetItem consistente(pair#hash)
  V-->>L: Thing, cuenta autorizada, vencimiento
  L->>L: Validar formato, cuenta y vigencia
  L->>I: DescribeThing autorizado
  L->>V: PutItem del vínculo por userId real
  L-->>A: Confirmar vínculo
  Note over L,I: Las órdenes posteriores modifican solo desired
```

```mermaid
sequenceDiagram
  participant ESP as ESP32
  participant S as Shadow + regla
  participant DB as Lambda + DynamoDB
  participant E as Exportador
  participant B as Navegador
  ESP->>S: reported con messageId
  S-->>ESP: ACK Shadow (no confirma DynamoDB)
  S->>DB: Validar y PutItem condicional
  E->>DB: Query por Thing/fechas, todas las páginas
  DB-->>E: Registros y capacidad consumida
  E->>E: Validar, excluir TTL, deduplicar, guardar JSON atómico
  B->>E: Leer snapshot por servidor local cada 5 s
  B->>B: Filtrar, calcular e identificar primera aparición por ID
```

No se realiza control en nube adicional: las decisiones históricas orientan al usuario en el dashboard. Las razones y alternativas se analizan en reportes; no se afirma que un sondeo local constituye un servicio permanente de alertas.
