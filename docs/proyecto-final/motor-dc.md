# Sustitución del servo por motor DC — 9 diciembre 2026

Decisión del equipo: motor identificado como RF-510-18280, declarado de 3 V; módulo L298N marcado ZX-040; adaptador externo de 9 V DC y regulador ajustable LM2596. Se dispone de multímetro. No se cuenta con ficha confirmada del motor, corriente de bloqueo, corriente nominal del adaptador ni validación del montaje. La referencia impresa no demuestra esas características.

## Cableado propuesto

| Conexión | Destino / condición |
|---|---|
| GPIO18 | ENA del L298N directamente; retirar su jumper. Sin resistencia externa |
| GPIO19 | IN1 del L298N |
| GPIO25 | IN2 del L298N |
| OUT1 / OUT2 | Motor; comprobar sentido mecánico con montaje desenergizado antes de invertir cables |
| GND | Común entre ESP32, L298N, LM2596 y adaptador |
| Adaptador 9 V DC | Entrada del LM2596, respetando polaridad |
| Salida LM2596 | Entrada de potencia Vs del L298N, marcada habitualmente +12 V; identificar en la placa |
| Alimentación lógica L298N | 5 V regulados independientes de Vs cuando se retira el jumper del regulador de 5 V; confirmar placa y fuente antes de conectar |
| ESP32 | USB; no unir positivos externos de 5 V con USB sin un circuito apropiado |

PIR GPIO27 y nivel GPIO26 conservan su conexión. RGB de cátodo común: GPIO21 → resistencia de 220 Ω → ánodo rojo; GPIO22 → resistencia de 220 Ω → ánodo verde; GPIO23 → resistencia de 220 Ω → ánodo azul; cátodo común a GND. Usar una resistencia por color, no una compartida en el cátodo. Esta revisión sustituye los 330 Ω del montaje histórico por los 220 Ω disponibles; comprobar corriente/brillo con el LED real, cuya ficha no está confirmada. ENB/canal B no se usa: mantenerlo deshabilitado según la placa, sin motor conectado.

**Revisión sin resistencia de 10 kΩ:** ENA queda conectado directamente a GPIO18. No sustituirla por 220 Ω ni dejar el jumper ENA instalado: ese jumper mantiene habilitado el puente y puede conectar el GPIO a la alimentación del módulo. El firmware configura ENA como salida baja al principio de `DcMotor::begin()`, y lo mantiene bajo durante reposo y recuperación. Esto no garantiza su nivel antes de ejecutar el firmware, con el ESP32 apagado, durante reset o si se desconecta la señal. Un pull-down habilitado por software tampoco resuelve el intervalo anterior a la inicialización; no se presenta como equivalente a una resistencia externa.

Este montaje sin polarización externa se limita a pruebas supervisadas: mantener desconectada la potencia del motor al encender, reiniciar o programar el ESP32; iniciar el controlador y confirmar ENA bajo antes de habilitar potencia. Antes de apagar el ESP32, desconectar la potencia del motor. Un reinicio inesperado mientras hay potencia sigue sin estar protegido; no declarar arranque seguro ni funcionamiento desatendido. Para garantizar un estado deshabilitado independiente del firmware se necesita polarización o una etapa de habilitación de hardware, fuera de los componentes disponibles declarados. Las resistencias de 220 Ω se reservan para el RGB.

**La alimentación lógica de 5 V debe resolverse y verificarse físicamente antes de energizar.** Al reducir Vs con el LM2596 no se debe asumir que el regulador integrado de 5 V del módulo seguirá funcionando. El jumper ENA y el jumper del regulador de 5 V son distintos. No conectar simultáneamente una salida del regulador integrado y una fuente externa de 5 V.

El L298N no es un regulador de 3 V: su caída de tensión depende de la corriente. No fijar una salida del LM2596 por simple resta de una caída supuesta. Comprobar polaridad y tensión primero sin motor, y verificar después la tensión en bornes del motor y comportamiento de la fuente bajo carga. No exceder la tensión admitida por el motor ni compensar a ciegas aumentando Vs. La compatibilidad de este puente con el motor de baja tensión queda pendiente de ensayo y ficha. Si no se obtiene una alimentación adecuada, revisar la etapa de potencia antes de usar el mecanismo. Cargas siempre ≤12 V DC.

Un multímetro convencional puede no capturar el pico de arranque ni medir con precisión un pulso de 500 ms. Medir duración de ENA con analizador lógico u osciloscopio cuando esté disponible; no presentar el valor de firmware como una medición eléctrica. Verificar corriente nominal del adaptador y capacidad real del regulador/puente frente al motor bajo carga; no realizar un bloqueo deliberado sin procedimiento y limitación de corriente adecuados.

Referencia de funcionamiento: [ST L298, tabla de control y especificaciones](https://www.st.com/resource/en/datasheet/l298.pdf). ENA bajo deja salida libre; no invertir ni aplicar frenado. [Módulo L298N habitual](https://make.cs.umass.edu/uc/l298n.html): regulador de lógica y jumpers. Confirmar correspondencia con el ejemplar ZX-040.

```mermaid
flowchart LR
    A[Adaptador 9 V DC] --> B[LM2596 ajustable]
    B --> C[Vs del L298N]
    L[5 V lógica: conexión pendiente de validar] --> C
    E[ESP32: ENA18 directo / IN1 19 / IN2 25] --> C
    E --> RLED[GPIO21/22/23: una resistencia de 220 ohm por color]
    RLED --> RGB[RGB de cátodo común a GND]
    C --> M[Motor RF-510-18280 declarado 3 V]
    M --> R[Retorno completamente mecánico]
    G[GND común: adaptador / regulador / puente / ESP32]
```

## Control y calibración

`firmware/include/DcMotor.h` define `kPulseMs=500` y `kRecoveryMs=3000`. La calibración se realiza en código y exige recompilar; no hay comando de Alexa ni campo desired para modificar esos tiempos. `DcMotor` controla GPIO y temporización; `Ambientador` coordina sensores, órdenes y eventos.

```mermaid
stateDiagram-v2
    [*] --> recovering: arranque, ENA=0
    recovering --> idle: al menos 3000 ms desde deshabilitación
    idle --> powered: nueva activación aceptada
    powered --> recovering: 500 ms, ENA=0, contar pulso
```

Durante powered se ordena IN1=1, IN2=0, ENA=1. En recovering e idle, ENA=0; no hay movimiento de retorno comandado. recovering significa espera de protección, no retorno observado. El arranque también espera 3 s, sin contar un pulso. Los tiempos usan resta de enteros sin signo para tolerar el desbordamiento de millis. El control no usa delay; el apagado ocurre en la primera vuelta de loop al vencer el plazo, con tolerancia física pendiente de medición.

El intervalo automático existente (5–86400 s entre inicios) sigue siendo independiente. Voz puede saltarse ese intervalo, pero nunca los 3 s de recuperación. PIR requiere un nuevo flanco; los flancos durante ocupación no se encolan. Una orden desired pendiente se vuelve a consultar al quedar libre; persiste deduplicación por activationId. El Shadow admite una activación pendiente, no una cola de órdenes. Nivel bajo solo avisa.

Las operaciones síncronas MQTT/TLS siguen reservadas a idle. La cola RAM, el límite de publicación y el reporte periódico se conservan. Durante el ciclo, los estados se capturan localmente y pueden llegar después a AWS: sampledAt/observedAtMs indican su antigüedad. Un corte de energía no garantiza completar el pulso ni registrar su fin; persistir activationId evita repetirlo al reiniciar.

## Contrato v5 y migración

| Campo reported | Significado |
|---|---|
| schemaVersion | 5 para motor DC; 4 sigue permitido para histórico del servo |
| motorState | idle / powered / recovering, fase aplicada por software |
| motorEnabled | Booleano: orden GPIO ENA, verdadero solo en powered; no mide corriente |
| motorPulseMs | 500 inicial; duración configurada, no duración medida; validador admite 1–10000 ms |
| motorRecoveryMs | 3000 inicial; espera configurada; validador admite 3000–60000 ms |
| cyclesSinceBoot | Pulsos terminados desde arranque; no atomizaciones comprobadas |
| event.actuator | motor o rgb en v5; servo o rgb en v4 |

Transiciones motor válidas: idle→powered, powered→recovering y recovering→idle. El contador y el dashboard cuentan **powered→recovering** una vez. La transición recovering→idle del arranque no cuenta una dosis. El histórico v4 conserva returning→idle como ciclo completado. Ambos se agrupan por origen voz/edge, sin sumar el contador acumulado. No se convierten registros antiguos ni se atribuyen al motor DC.

Los demás campos v4 conservan su significado, incluidos identificadores `p4-...`, claves, TTL de siete días, nivel, PIR, origen, modo e intervalo. Los mensajes v5 incluyen servoState/servoAngle nulos para retirar esos campos del Shadow; el almacenamiento no los conserva. Ejemplo: `infra/shadow-motor.example.json`. Alexa escribe exclusivamente desired; consulta motorState con compatibilidad para servoState histórico. Reportes siguen usando exportVersion=1 porque el contenedor no cambia.

Cambios AWS preparados localmente, **no desplegados ni verificados en la cuenta**. Antes de cualquier actualización comprobar elegibilidad y consumo de capa gratuita. Orden de migración: actualizar Lambda de almacenamiento para v4/v5, regla IoT para ambas versiones, backend Alexa y exportador/dashboard; después cargar firmware real validado. La regla SQL se incorpora al paquete mediante `scripts/prepare_deployment.py`. No crear recursos nuevos, ampliar IAM ni borrar vinculaciones/histórico. No ejecutar el smoke remoto sin verificar costos y alcance; su carga sintética ahora es v5. Las evidencias de AWS anteriores no verifican esta revisión.

## Pruebas manuales fundamentales y rúbrica

1. **RF1/RF3, montaje:** comprobar alimentación lógica y potencia; con potencia del motor desconectada, observar ENA durante arranque/reset y confirmar salida baja después de inicialización. El montaje sin resistencia no garantiza el nivel previo. Verificar salida libre y medir pulso/recuperación en diez activaciones supervisadas. Comprobar retorno mecánico antes de otra activación, sin inversión. No certificarlo solo con serial.
2. **RF2/RF6/RF9, voz y control:** dos usuarios vinculados; activar, consultar motor, repetir durante pulso/recuperación y reconectar con desired pendiente. Verificar no solapamiento, deduplicación y estados informados sin afirmar movimiento medido.
3. **RF1/RF10, automático y nivel:** PIR estabilizado, nuevos flancos, intervalo automático y nivel bajo; confirmar que rojo nunca bloquea dosis. Repetir sin WiFi y durante portal.
4. **RF12/RF17/RF18, datos:** comprobar eventos v5 en Shadow/histórico, un pulso por powered→recovering, ninguna dosis por recuperación inicial y lectura conjunta con v4. Verificar filtros, origen, TTL y ausencia de campos privados en exportación.

Pruebas locales y compilación se registran por separado en `evidencias/proyecto-final/motor-dc-verificacion.md`. Hardware, alimentación, AWS y Alexa reales permanecen pendientes. Se preservan informes, fotografías y registros históricos P3/P4; no se genera informe final nuevo.
