# Diseño incremental del Proyecto Final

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

La lógica de servo no usa esperas; se retiró `delay(5)` del loop. El cliente MQTT sigue siendo propiedad exclusiva de Ambientador, con conexiones TLS solo en reposo. Esas conexiones síncronas pueden retrasar la detección de un nuevo flanco PIR: se debe medir antes de certificar el límite de 100 ms bajo fallos de AWS. El procesamiento del portal no constituye garantía de tiempo real ni de memoria dinámica suficiente: medir ambos en placa.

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

Durante portal y desconexión se conservan PIR, servo, nivel/RGB y cola RAM limitada a 32 registros. El nivel bajo nunca impide dosis. Tras recuperar WiFi se sincroniza reloj, conecta MQTT y solicita desired pendiente, conservando deduplicación por activationId. Los estados de red no se publican como mediciones del sensor ni modifican el contrato Shadow v4.

Se mantienen los [diagramas eléctricos, bloques y secuencias P4](../practica4/diseno.md); la única interacción local nueva es el USB existente. No se introducen conexiones ni supuestos eléctricos adicionales.

Referencia de implementación: [WiFiManager 2.0.17](https://github.com/tzapu/WiFiManager/tree/v2.0.17). La interfaz y los plazos se documentan en [configuración](configuracion.md).
