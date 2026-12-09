# Conexiones del circuito completo

Guía de montaje vigente desde el 9 de diciembre de 2026. Usa el motor DC de 3 V del atomizador en lugar del servo histórico. La alimentación del motor, la fuente lógica del L298N, la compatibilidad del motor y el arranque seguro de la placa están pendientes de medición y ficha. No energizar el mecanismo hasta completar las comprobaciones de la sección **Peligros y secuencia segura**.

No se deben usar como evidencia los registros, fotos o diagramas del servo. Las pruebas físicas anteriores no validan este montaje.

## Lista completa de componentes

### Electrónica

| Componente | Uso en el proyecto | Estado o condición |
|---|---|---|
| ESP32 DOIT DEVKIT V1 | Control Edge, WiFi, MQTT TLS, Shadow y NVS | Placa física declarada |
| HC-SR501 PIR | Detecta presencia/movimiento | GPIO27, estabilización de 60 s |
| XKC-Y23A-NPN | Detecta nivel puntual del recipiente mediante NPN de colector abierto | GPIO26, filtrado de 500 ms |
| LED RGB de cátodo común | Verde = nivel suficiente; rojo = nivel bajo | GPIO21 rojo, GPIO22 verde, GPIO23 azul |
| Motor DC RF-510-18280 declarado de 3 V | Actuador del atomizador | Ficha nominal y corriente reales pendientes |
| L298N canal A, placa marcada ZX-040 | Puente de potencia del motor DC | Pines reales y regulador de lógica pendientes de identificar |
| LM2596 ajustable | Convierte 9 V DC hacia una tensión adecuada para el montaje | Ajuste y tensión bajo carga pendientes |
| Adaptador 9 V DC | Entrada de potencia | Corriente disponible pendiente de confirmar |
| USB del ESP32 | Alimentación lógica, carga y puerto serial/portal | No unir con otra fuente de 5 V |
| Dos o tres resistencias de 220 Ω | Una por canal del RGB | Reservar para rojo, verde y azul |
| Protoboard o base de fijación | Interconexión temporal y montaje | Mantener alimentación separada de señal |
| Cables macho/macho y macho/hembra | Conexiones entre módulos y placa | Criterios de sección y longitud adecuados |
| GND común | Referencia compartida | Obligatorio |
| Contenedor no metálico | Permite la detección óptica/capacitiva del sensor | No usar lata metálica |
| PC con monitor USB | Compilación, carga, puerto 115200 y portal `WIFI` | No expone secretos |

### Software y nube

| Componente | Uso |
|---|---|
| Firmware PlatformIO/Arduino | Ejecuta PIR, nivel, RGB y motor |
| AWS IoT Core/Shadow | Intercambia `desired` y `reported` por MQTT TLS |
| Alexa Developer Console | Skill de voz en español |
| Lambda de Alexa | Vincula usuario/Thing y escribe solo `desired` |
| IoT Rules y Lambda de almacenamiento | Validan y guardan reportes/eventos |
| DynamoDB | Vinculaciones e histórico |
| Python local | Exportador y dashboard de reportes |

El circuito físico no contiene AWS, Alexa ni el PC: intervienen por la conexión WiFi del ESP32 y por el USB durante configuración.

## Convención de pinout del ESP32

| Señal | GPIO del ESP32 | Conecta con |
|---|---:|---|
| PIR salida | 27 | OUT de HC-SR501 |
| Nivel XKC | 26 | OUT NPN del XKC-Y23A-NPN |
| RGB rojo | 21 | Resistencia de 220 Ω → ánodo rojo |
| RGB verde | 22 | Resistencia de 220 Ω → ánodo verde |
| RGB azul | 23 | Resistencia de 220 Ω → ánodo azul |
| Motor ENA | 18 | ENA del canal A del L298N |
| Motor IN1 | 19 | IN1 del canal A del L298N |
| Motor IN2 | 25 | IN2 del canal A del L298N |
| USB | USB | Alimentación lógica y programación |
| GND | GND | Masa común |

El LED integrado de la placa se mantiene como indicador de estado separado del RGB externo.

## Diagrama de conexiones borne a borne

Los nombres indican etiquetas eléctricas, no posiciones físicas ni colores de cables. `GPIO18` significa el pin rotulado 18/D18, no el decimoctavo pin del conector. Identificar cada borne en la placa real antes de conectar. El sensor infrarrojo contemplado aquí es el PIR HC-SR501 del proyecto; si el instalado es otro modelo, su pinout debe confirmarse.

```mermaid
flowchart LR
  AP["Adaptador +9 V"] --> LI["LM2596 IN+"]
  AN["Adaptador negativo"] --- LN["LM2596 IN−"]
  LO["LM2596 OUT+ ajustado; valor pendiente"] --> VS["L298N Vs / +12V"]
  LG["LM2596 OUT−"] --- STAR["G: distribuidor común de GND"]
  STAR --- DG["L298N GND: retorno de potencia directo"]
  STAR --- EG["ESP32 GND: cable de referencia"]
  STAR --- SG["Riel GND de sensores y RGB"]
  SG --- PG["PIR GND"]
  SG --- XG["XKC GND"]
  SG --- RC["RGB cátodo común"]
  USB["USB"] --> ESP["ESP32"]
  ESP -- "GPIO18; jumper ENA retirado" --> EN["L298N ENA"]
  ESP -- "GPIO19" --> I1["L298N IN1"]
  ESP -- "GPIO25" --> I2["L298N IN2"]
  O1["L298N OUT1"] --- M["Motor DC declarado 3 V"]
  M --- O2["L298N OUT2"]
  F["Fuente lógica 5 V: origen pendiente de verificar"] -. "Solo con configuración del regulador confirmada" .-> V5["L298N 5V lógico"]
  FG["Negativo de fuente lógica externa, si se usa"] --- STAR
  S5["5 V de sensores: fuente existente verificada"] --> PV["PIR VCC"]
  S5 --> XV["XKC VCC"]
  SN["Retorno de fuente de sensores"] --- STAR
  PO["PIR OUT"] -- "0..3.3 V" --> P27["ESP32 GPIO27"]
  XO["XKC OUT NPN"] -- "Pull-up interno a 3.3 V" --> P26["ESP32 GPIO26"]
  R21["ESP32 GPIO21"] --> RR["220 Ω"] --> RA["RGB ánodo rojo"]
  R22["ESP32 GPIO22"] --> RG["220 Ω"] --> GA["RGB ánodo verde"]
  R23["ESP32 GPIO23"] --> RB["220 Ω"] --> BA["RGB ánodo azul"]
```

En un módulo LM2596 no aislado, IN− y OUT− pertenecen a la misma masa: comprobar continuidad con todo desconectado. Esa unión interna completa el retorno hasta el adaptador; no representa un cable omitido que haya que añadir a ciegas. Los distintos nodos L298N del dibujo son bornes de **la misma placa**. La línea punteada de 5 V es una conexión condicionada, todavía no validada en el ejemplar.

**El motor se conecta únicamente entre OUT1 y OUT2. Ninguno de sus dos cables se conecta directamente al GND común.** El borne marcado `+12V` es la entrada de potencia del puente; su etiqueta no ordena aplicar 12 V a este motor de 3 V.

## Conexiones de potencia

```mermaid
flowchart TB
  AD[Adaptador DC 9 V] --> LM[LM2596 ajustable]
  LM --> VS[L298N: borne Vs / +12 V]
  VS --> BR[Puente L298N: OUT1 y OUT2]
  BR --> M[Motor DC declarado 3 V]
  LOG["5 V de lógica del L298N: resolución pendiente"] --> LB[L298N alimentación lógica]
  USB[USB del ESP32] --> EESP[ESP32: 5 V/VUSB y GND]
  G[GND común] --- AD
  G --- LM
  G --- VS
  G --- LB
  G --- EESP
  G --- PIR[HC-SR501]
  G --- XKC[XKC-Y23A-NPN]
  G --- RGB[RGB cátodo común]
```

### GND común

Conectar un único GND común entre:

- GND del adaptador o de su conector.
- GND de entrada y salida del LM2596.
- GND del L298N.
- GND del ESP32.
- GND del HC-SR501.
- GND del XKC-Y23A-NPN.
- Cátodo del RGB.

No usar el GND como punto de conmutación de una carga: usar cables cortos y una masa continua.

### Cómo realizar físicamente el GND común

GND común significa que todas las señales tienen la misma referencia de 0 V. No significa unir los positivos de las fuentes ni conectar a tierra de un enchufe. El USB ya une el ESP32 con su alimentación, pero **no sustituye el cable entre GND del ESP32 y GND del L298N**.

Con adaptador, USB y cualquier otra fuente desconectados:

1. Elegir un distribuidor o bornera de masa **G**, cerca del L298N. Debe permitir sujetar cada cable correctamente; no amontonar cables sueltos en un borne.
2. Llevar `LM2596 OUT−` a G mediante un conductor adecuado para la corriente del motor.
3. Llevar `L298N GND` a G mediante otro conductor corto de potencia. El retorno del motor no debe atravesar el ESP32 ni un riel de protoboard o cable fino de señal.
4. Llevar un pin `GND` del ESP32 a G con un cable de referencia. Basta uno; no hace falta ocupar todos los pines GND de la placa.
5. Llevar G al riel negativo de la protoboard donde están GND del PIR, GND del XKC y cátodo del RGB. Si esos sensores ya funcionan, conservar sus conexiones y comprobar que su riel realmente llega a G.
6. Si el riel está cortado a mitad o se usan ambos lados de la protoboard, puentear solo las secciones elegidas como GND y comprobar continuidad. Las líneas pintadas no garantizan continuidad eléctrica.
7. Si se utiliza una fuente independiente de 5 V para la lógica o los sensores, conectar su negativo a G. Su positivo sigue siendo una red separada: no unirlo a USB/5V del ESP32 ni a OUT+ del LM2596.
8. Conectar el negativo del adaptador a `LM2596 IN−` y verificar la continuidad interna IN−/OUT− del módulo antes de dar por cerrada la masa común.

```text
Adaptador (−) ── IN− [LM2596] OUT− ── G (bornera)
                   unión interna       ├── L298N GND  [retorno de potencia]
                   por verificar       ├── ESP32 GND  [referencia de señal]
                                       ├── riel GND ── PIR / XKC / cátodo RGB
                                       └── negativo de 5 V externo, si se usa

L298N OUT1 ── motor ── OUT2 L298N       (sin cable del motor a G)
```

**Comprobación sin tensión:** multímetro en continuidad/ohmios, una punta en GND del L298N y la otra sucesivamente en GND del ESP32, OUT− e IN− del LM2596, negativo del adaptador, GND de ambos sensores y cátodo RGB. Debe haber una resistencia próxima a la de las puntas cortocircuitadas, no circuito abierto. No medir continuidad con fuentes conectadas. Comprobar además que no existe un cortocircuito persistente entre cada positivo y GND; los condensadores pueden producir una indicación transitoria.

**Comprobación con tensión:** cambiar a voltios DC, punta negra en GND del L298N y roja en GND del ESP32. Debe ser cercano a 0 V también durante el intento de arranque. Una diferencia apreciable o inestable exige revisar retornos y contactos. Un multímetro puede no ver transitorios: esta medida complementa la continuidad, no demuestra ausencia de ruido.

### Adaptador, LM2596 y motor

1. Verificar con un multímetro la polaridad del adaptador antes de introducirlo al LM2596.
2. Ajustar la salida del LM2596 **sin el motor conectado**.
3. Conectar la salida ajustada al borne de potencia `Vs` del L298N que la placa identifica como `+12 V`, `12V` o equivalente.
4. Medir tensión en vacío y luego tensión y comportamiento bajo carga con el motor instalado.
5. No fijar Vs por una resta hipotética de la caída del puente. El L298N no regula a 3 V y su caída depende de la corriente.
6. No exceder los 12 V de carga ni aumentar Vs a ciegas. Verificar ficha/corriente del motor y capacidad real del adaptador, regulador y puente.

La tensión de Vs no debe asumirse compatible hasta probar el motor sin bloqueo mecánico y con corriente limitada.

### Alimentación lógica del L298N

La alimentación de 5 V de la lógica del ejemplar ZX-040 no está confirmada por medición. Antes de energizar:

- Identificar físicamente el jumper del regulador de 5 V y los bornes marcados `5V`, `+5V` o `5V-EN`.
- Determinar si el regulador integrado suministra 5 V o si necesita una entrada lógica externa.
- Si se usa alimentación externa de 5 V, no conectar simultáneamente la salida del regulador integrado del módulo.
- No unir el 5 V externo con el 5 V USB del ESP32 sin un circuito adecuado.
- Medir primero polaridad y tensión con el motor desconectado.

La condición física no resuelta impide afirmar qué jumper o borne lógico corresponde al ejemplar. No cerrar esta decisión por colores de cables ni por una placa de otro modelo.

**No confundir los dos jumpers:** ENA habilita el canal A; debe retirarse para conectar GPIO18. `5V-EN` habilita habitualmente el regulador integrado; su función debe confirmarse en el ZX-040. Retirar ENA no alimenta la lógica ni reemplaza 5V-EN.

En módulos habituales, con el regulador habilitado el borne 5V actúa como salida; con el regulador desconectado puede usarse como entrada de una fuente regulada de 5 V. Esta descripción no confirma el circuito del ejemplar. Si Vs se ha reducido a 3 V, no se puede esperar que un regulador reductor integrado obtenga 5 V de ella. Tampoco alimentar la lógica con 3V3: el L298 especifica VSS de 4.5 a 7 V, nominal 5 V. Sus entradas admiten un alto de 3.3 V del ESP32 bajo las condiciones de ficha; no necesitan recibir 5 V desde los GPIO. Ver [ficha de ST, tablas 4 y 6](https://www.st.com/resource/en/datasheet/l298.pdf) y [referencia del módulo habitual](https://make.cs.umass.edu/uc/l298n.html).

Queda por confirmar: tensión real de OUT+/OUT− del LM2596, origen de los 5 V lógicos, estado de 5V-EN y corriente nominal del adaptador. No hay todavía una consigna numérica validada para Vs del motor de 3 V.

## Conexión del HC-SR501

| Bornes PIR | Destino |
|---|---|
| VCC | 5 V, verificar que el ejemplar admite esa alimentación |
| GND | GND común |
| OUT | GPIO27 del ESP32 |

Antes de conectar, verificar que OUT nunca entrega 5 V de forma directa. Si la salida excede el nivel lógico de 3.3 V, debe añadirse adaptación de nivel y no se debe asumir que el ESP32 la soporta.

El firmware estabiliza el sensor durante 60 s. Un nuevo flanco alto activa el modo automático solo si el motor está libre, el modo está activo y transcurrió el intervalo configurado.

## Conexión del XKC-Y23A-NPN

| Bornes/salida | Destino |
|---|---|
| VCC | Fuente 5 V identificada en el ejemplar |
| GND/emisor | GND común |
| OUT/colector NPN | GPIO26 del ESP32 |

GPIO26 se configura con `INPUT_PULLUP`. El pull-up interno es una polarización hacia 3.3 V, no un adaptador de 5 V. La salida debe medir 0..3.3 V reales.

El firmware interpreta `LOW` como líquido detectado/nivel suficiente (verde) y `HIGH` como líquido no detectado/nivel bajo (rojo), según `LevelIndicator.cpp`. Esta polaridad debe contrastarse con el sensor real antes de cambiar el código. Antes de montar:

1. Medir OUT desconectado.
2. Medir OUT con líquido detectado y no detectado.
3. Confirmar que no existe pull-up de 5 V en la salida.
4. Solo entonces conectar el nodo al GPIO26.

No instalar resistencia externa de señal ni enlazar OUT a 3V3. Colocar el sensor por fuera del recipiente, a la altura física mínima deseada, y usar un recipiente no metálico compatible con la fragancia.

## Conexión del RGB de cátodo común

| Cable visible | Conexión |
|---|---|
| Ánodo rojo | GPIO21 → resistencia propia de 220 Ω → ánodo rojo |
| Ánodo verde | GPIO22 → resistencia propia de 220 Ω → ánodo verde |
| Ánodo azul | GPIO23 → resistencia propia de 220 Ω → ánodo azul |
| Cátodo común | GND común |

Usar una resistencia de 220 Ω por color. No reemplazar las tres por una resistencia compartida en el cátodo. Identificar los ánodos con el esquema del LED real; no asumir colores por posición o cable.

PWM:

- Nivel bajo: rojo encendido, verde apagado, azul apagado.
- Nivel suficiente: verde encendido, rojo apagado, azul apagado.
- Arranque sin lectura estable: RGB apagado hasta estabilizar el filtrado de 500 ms.

El LED bajo solo avisa. Nunca impide una dosis automática ni por voz.

## Conexión del L298N y motor DC

Retirar el jumper ENA del canal A y dejar ENA deshabilitado por defecto. Conectar:

| L298N canal A | Destino |
|---|---|
| ENA | GPIO18 directo |
| IN1 | GPIO19 |
| IN2 | GPIO25 |
| OUT1 | Terminal 1 del motor DC |
| OUT2 | Terminal 2 del motor DC |
| GND | GND común |
| Vs | Salida regulada del LM2596 |
| Alimentación lógica | Conexión pendiente de identificar y medir |

No colocar resistencia en ENA. No reinstalar el jumper ENA.

Orden lógico aplicado por firmware:

- Reposo, recuperación y arranque inicial: ENA bajo.
- Pulso activo: IN1 alto, IN2 bajo, ENA alto durante 500 ms.
- Fin del pulso: ENA bajo; IN1 permanece alto e IN2 bajo. Solo durante la inicialización ambos se fijan bajos. ENA bajo deshabilita el puente independientemente de esa diferencia.
- Recuperación libre mínima: ENA bajo durante al menos 3000 ms.

No se aplica frenado ni inversión eléctrica. Girar o invertir los terminales del motor solo cambia el sentido mecánico y debe hacerse con potencia desconectada.

Antes de fijar el mecanismo:

1. Desconectar OUT1/OUT2 o desconectar Vs.
2. Energizar solo la placa y confirmar por firmware que ENA queda bajo tras inicializar.
3. Confirmar `idle`/`recovering`, protección de arranque y cables.
4. Conectar el motor sin carga mecánica.
5. Medir la tensión real en sus bornes durante el arranque.
6. Confirmar corriente disponible y ausencia de bloqueos térmicos o reinicios.
7. Si no existe un rango 3 V apropiado y seguro, detener la prueba y revisar la etapa de potencia.

El L298N no garantiza por sí mismo la tensión nominal del motor ni un arranque seguro. El pulso de 500 ms y la recuperación de 3 s siguen siendo temporizaciones de firmware; no equivalen a mediciones eléctricas de duración, corriente o movimiento mecánico.

## Diagnóstico: los sensores funcionan, pero el motor no se activa

Seguir este orden permite separar cableado, alimentación, señal y carga. No afirmar que el puente recibe una señal solo porque el Shadow informa `motorEnabled=true`: ese campo representa la orden del firmware, no una medición eléctrica.

| Paso | Comprobación | Interpretación / siguiente acción |
|---|---|---|
| 1. Sin fuentes | Continuidad entre GND del ESP32 y GND del L298N, siguiendo la sección anterior | Si está abierta, completar el GND común antes de continuar |
| 2. Sin fuentes | GPIO18→ENA, GPIO19→IN1, GPIO25→IN2; motor entre OUT1/OUT2; jumper ENA retirado | No usar OUT3/OUT4: son el canal B. No confundir ENA con el pin de 5 V que estaba unido por el jumper |
| 3. Motor desconectado | Medir alimentación lógica del L298N respecto de su GND | Debe existir la alimentación lógica nominal de 5 V con el origen/jumper correctamente identificados; un LED encendido no basta para comprobarla |
| 4. Motor desconectado | Medir Vs respecto de GND del L298N y comparar con OUT+/OUT− del LM2596 | Si falta tensión en Vs, revisar alimentación, polaridad, apriete y conductor; no aumentar la consigna para intentar resolverlo |
| 5. Orden aceptada | Verificar que el firmware entra en `powered` | Si no entra, revisar activación, modo automático, nuevo flanco PIR tras 60 s de estabilización, intervalo y recuperación de al menos 3 s. El nivel bajo no bloquea |
| 6. Señales en el puente | Durante `powered`, medir ENA e IN1 altos e IN2 bajo, respecto del GND local del L298N | Si la señal existe en el ESP32 pero no en la entrada del puente, revisar cable, pin, contacto y masa. El pulso dura solo 500 ms |
| 7. Salida del puente | Medir tensión diferencial entre OUT1 y OUT2 durante el pulso, primero sin motor | Si hay lógica, Vs y entradas correctas pero no salida, revisar el módulo. Sin carga la medida no certifica capacidad de arranque |
| 8. Bajo carga, solo tras validar alimentación | Con motor libre y límite de corriente adecuado, observar Vs y tensión en sus bornes durante el intento | Si Vs cae, revisar fuente, regulador y cables. Si Vs permanece pero el motor no arranca, evaluar caída del puente, corriente de arranque, contactos y mecanismo; no concluir avería sin medir |

Para voltajes estáticos colocar las puntas en COM y V/Ω, seleccionar voltios DC y medir en paralelo. **No poner el multímetro en amperios entre positivo y GND**: produciría un cortocircuito. No improvisar una prueba de corriente de bloqueo.

Un multímetro lento puede mostrar cero o un valor intermedio aunque exista el pulso de 500 ms; no alargar el pulso ni dejar ENA puenteado para facilitar la lectura. Si no captura el evento, registrar la medición como inconclusa y usar instrumental apropiado. Con osciloscopio de banco, conectar las masas de las sondas solo al GND común: **nunca a OUT1 u OUT2**. Para observar el voltaje del motor usar sonda diferencial adecuada o dos canales referidos a GND y su resta.

| Estado del firmware | ENA / GPIO18 | IN1 / GPIO19 | IN2 / GPIO25 | Resultado previsto |
|---|---|---|---|---|
| Tras `begin()`, recuperación inicial | LOW | LOW | LOW | Puente deshabilitado |
| Primer `idle`, antes de activar | LOW | LOW | LOW | Puente deshabilitado |
| `powered`, 500 ms configurados | HIGH | HIGH | LOW | Alimentación del motor en un sentido |
| `recovering` y `idle` tras un pulso | LOW | HIGH | LOW | Salida libre; retorno mecánico |

Los HIGH son señales de aproximadamente 3.3 V del ESP32; los LOW, próximas a 0 V. Medirlas respecto de GND del L298N. Antes de `begin()` o durante reset estos estados no están garantizados en el montaje sin polarización externa.

Registrar solo datos medidos: tensión LM2596 en vacío, tensión lógica, Vs durante el intento, tensión diferencial del motor si se logra capturar, estado de ambos jumpers y si hubo movimiento o reinicio. Estos pasos amplían la comprobación de montaje RF1/RF3 de [motor-dc.md](motor-dc.md); no constituyen evidencia de que las pruebas ya se realizaron.

## Conexión USB y portal WiFi

La placa debe estar alimentada por USB para carga, serial y portal. No unir USB 5 V con otra fuente de 5 V externa.

Para abrir el portal:

1. Cargar el entorno real solo después de comprobar el montaje.
2. Abrir el monitor a 115200 baudios.
3. Sin credenciales válidas, buscar el AP `Ambientador-XXXXXX`.
4. Consultar la contraseña solo en el archivo local ignorado `firmware/include/portal_secrets.h`.
5. Conectar al AP y abrir `http://192.168.4.1`.
6. Introducir SSID y contraseña.
7. Para cambiar red con la placa conectada por USB, enviar `WIFI` seguido de Enter.

No escribir WiFi, certificados, claves privadas ni credenciales en este documento ni en Git.

## Peligros y secuencia segura

### Antes de energizar

- Desconectar OUT1/OUT2 del motor.
- Medir polaridades y GND.
- Confirmar que el estado de ENA es bajo antes de añadir potencia.
- Identificar todas las fuentes de 5 V.
- Verificar que no existe conexión entre USB y 5 V externo.
- Verificar que el pir no tiene salida cercana a 5 V y que el XKC no deja nivel superior a 3.3 V.
- Confirmar que todas las cargas permanecen por debajo de 12 V DC.

### Al encender y reiniciar

- Mantener la potencia de motor desconectada al encender, reiniciar, programar o apagar el ESP32.
- Confirmar ENA bajo después de `DcMotor::begin()`.
- Conectar Vs solo después de comprobar el aterrizaje correcto del jumper y la alimentación lógica del L298N.
- No realizar bloqueos deliberados ni pruebas sin límite de corriente adecuado.

El montaje sin resistencia externa de 10 kΩ en ENA no garantiza un nivel bajo antes de que el firmware ejecute `begin()`, durante reset o antes de inicialización. Tampoco protege ante reinicio inesperado con potencia conectada. Para deshabilitación independiente del firmware se requiere una polarización o etapa de habilitación de hardware que no está declarada en el prototipo actual.

## Prueba de montaje paso a paso

1. **Inicialización:** sin motor ni RGB energizados, cargar el entorno real y confirmar arranque, GND común y señal de serial.
2. **ENA:** medir GPIO18/ENA y confirmar bajo después de inicialización. Repetir reset con potencia del motor desconectada.
3. **PIR:** observar GPIO27; confirmar estable durante 60 s y flancos válidos.
4. **XKC:** medir GPIO26 vacío y con nivel detectado; confirmar LOW esperado tras el filtrado de 500 ms.
5. **RGB:** probar GPIO21/22/23 con una resistencia propia de 220 Ω por color.
6. **Fuente:** ajustar LM2596 y medir tensión sin motor.
7. **Motor:** medir bajo carga sin bloqueo mecánico. Confirmar 500 ms programados, salida libre al terminar y recuperación de al menos 3 s.
8. **Retorno mecánico:** comprobar que el atomizador vuelve por sí solo sin inversión eléctrica ni conexión de frenado.
9. **Integración:** ejecutar PIR, nivel bajo, voz y modo automático solo después de comprobar potencia y ausencia de reinicios.

## Comprobación rápida de cada pin

| Punto | Resultado esperado |
|---|---|
| GPIO18 vs GND | Bajo en reposo/recovery; alto solo durante powered |
| GPIO19 vs GND | Bajo o alto según IN1 aplicado; sin PWM |
| GPIO25 vs GND | Bajo en reposo; bajo durante sentido ordinario IN2 |
| GPIO27 vs GND | Cambia con el PIR después de estabilización |
| GPIO26 vs GND | Bajo con líquido detectado; alto sin líquido, según polaridad real |
| GPIO21/22/23 vs GND | PWM solo en el color correspondiente |
| Cátodo RGB vs GND | Cero voltaje eléctrico de referencia común |
| OUT1/OUT2 | Pulsos libres/activos solo con montaje supervisado |

Los valores anteriores describen lógica, no prueban tensión, corriente o duración física. Medir con un analizador lógico u osciloscopio para validar el pulso y los 3 s.
