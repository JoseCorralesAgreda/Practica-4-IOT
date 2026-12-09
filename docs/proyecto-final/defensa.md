# Preparación de la demo y defensa individual

Vigente desde el 9 de diciembre: [motor DC, circuito, temporización, contrato v5 y pruebas](motor-dc.md). Las evidencias anteriores del servo no validan este montaje.

Cada integrante debe explicar todo el sistema; los tres commits temáticos no acreditan tres autorías. Conservar la identidad Git real y registrar aportes individuales auténticos posteriores. No generar conclusiones de resultados antes de ejecutar los ensayos físicos.

## Recorrido de 20 minutos

| Tiempo | Acción |
|---|---|
| 0–2 min | Problema, hardware y montaje; límites del PIR, nivel binario y motor DC |
| 2–5 min | Abrir portal con USB WIFI, conectar a una red y explicar persistencia |
| 5–8 min | Vincular por código autorizado, consultas de estado y comando de voz |
| 8–10 min | Demostrar control Edge, intervalo y dosificación aun con nivel bajo |
| 10–12 min | Reconexión y desired pendiente; mostrar registro nuevo en dashboard y decisión |
| 12–20 min | Preguntas cruzadas a todos los integrantes |

Los ensayos de ≥30 min y diez repeticiones se presentan con evidencia previa verificable; no caben dentro de los veinte minutos. Preparar dos cuentas reales para F02 y dejar la skill en Test con el modelo final. Un permiso por código tiene una hora de validez; preparar el de la demo con anticipación suficiente. No mostrar códigos ni credenciales en las capturas publicables.

## Preguntas que todos deben poder responder

- ¿Quién escribe desired y quién reported? ¿Por qué el ACK del Shadow no confirma DynamoDB?
- ¿Cómo se distinguen orden al motor DC, fase aplicada, movimiento físico y cantidad atomizada?
- ¿Por qué un PIR alto sostenido no dispara repetidamente? ¿Qué ocurre con el intervalo si hay voz?
- ¿Cómo conviven portal y motor DC? ¿Qué esperas MQTT quedan y cuál es su impacto medido?
- ¿Qué persiste en NVS y qué se pierde si reinicia la cola RAM? ¿Cómo funciona activationId?
- ¿Por qué el código de alta exige la cuenta concreta? ¿Cómo se incorpora otro Thing sin editar el slot?
- ¿Por qué el rol de reportes no puede escribir? ¿Por qué 1 RCU/s no garantiza gratuidad?
- ¿Cómo Query pagina, incluye inserciones tardías y trata registros sin reloj o TTL vencido?
- ¿Por qué contar powered→recovering en v5 y returning→idle en v4 y no sumar cyclesSinceBoot? ¿Qué decisión permite cada reporte?
- ¿Por qué el informe P4 no verificó integridad con IDs que no se solapan ni latencia con tiempos pre-PutItem?
- ¿Qué demuestran los tests sintéticos y qué únicamente puede demostrar una prueba física?
- ¿Qué mejoras requeriría un producto real: emparejamiento autónomo, diagnóstico eléctrico, realimentación del actuador, historial durable y alertas?

## Cierre de construcción y entrega

Mantener el hardware confirmado. Fijar ESP32, motor DC y depósito sobre soporte estable; ordenar/proteger cableado; dejar PIR, RGB, USB y salida del atomizador accesibles. Documentar alimentación real, verificar ausencia de caídas al mover motor DC y conservar cargas ≤12 V DC. No deducir que un circuito es seguro por haber compilado.

Capturar montaje final, Test Alexa, Thing/Shadow, regla/acción, tabla/claves/TTL, roles/permisos y dashboard con datos reales. Sanitizar credenciales, códigos y userId sin borrar messageId necesarios para trazabilidad. Revisar enlaces y permisos de acceso antes de entregar. Publicación/push y envío LMS corresponden a pasos autorizados por el grupo; no se han ejecutado aquí.

Solo al culminar integración y mediciones se redacta el informe final propio con nueve secciones: caso/requisitos, análisis/diseño, implementación, pruebas, resultados, observaciones P4, conclusiones, recomendaciones y anexos. La revisión humana debe eliminar frases de proceso del agente y comprobar que estados y conclusiones coinciden con mediciones.
