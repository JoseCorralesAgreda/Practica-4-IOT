# Pruebas del Proyecto Final

Vigente desde el 9 de diciembre: [motor DC, circuito, temporización, contrato v5 y pruebas](motor-dc.md). Las evidencias anteriores del servo no validan este montaje.

No reutilizar los estados APROBADO del informe P4. Toda medición temporal final requiere al menos diez repeticiones válidas, media y máximo. Registrar errores, condiciones, versión, UTC, Thing e identificadores. La [verificación AWS del 6 de diciembre](despliegue-aws.md) acredita configuración y recorrido sintético, no hardware ni interacción de voz. Esas validaciones y las métricas físicas permanecen **No verificadas**.

| Caso | Procedimiento fundamental | Criterio/evidencia |
|---|---|---|
| F01 | Nivel suficiente/bajo con motor DC funcionando y PIR estabilizado | Rojo/verde correctos; diez tiempos nivel→color, meta ≤1,2 s |
| F02 | Vincular, consultar, cambiar modo/intervalo, activar y desvincular con dos usuarios | Aislamiento; diez tiempos voz→motor DC, meta ≤5 s |
| F03 | PIR, intervalo, voz y nivel bajo en ambos modos | Sin superposición; aviso no bloquea; diez tiempos Edge, meta ≤100 ms |
| F04 | Capturar serial e histórico de la misma ventana, deduplicar y sondear | Integridad ≥99 % por ID; diez latencias de visibilidad, meta ≤5 s |
| F05 | Desconectar, enviar desired, reconectar; reiniciar y llenar cola en ensayo controlado | Diez recuperaciones, meta ≤30 s; no repetir activationId; declarar pérdidas |
| F06 | Sistema completo durante ≥30 min | Sin reinicios/bloqueos; datos de toda la sesión en dashboard; costo verificado |
| F07 | Portal sin credenciales, red nueva, contraseña errónea, reinicio y USB WIFI | Persistencia y reapertura sin flashear; diez asociaciones válidas, meta ≤30 s; configurar con operador ≤120 s |
| F08 | Dashboard, filtros, datos nuevos, error y ausencia de datos | Diez medidas visibilidad→pantalla; meta ≤45 s; sin datos ficticios en evidencia |

Para F07: compilar/cargar con secretos reales, abrir monitor 115200 y enviar `WIFI` con fin de línea. La red AP y contraseña se consultan privadamente. Verificar continuidad del ciclo motor DC mientras se guarda una contraseña incorrecta y mientras el portal expira. Registrar heap libre y estabilidad con TLS/portal. No fotografiar contraseñas.

El entorno `compile-check` solo usa certificados ficticios y no debe cargarse. Un resultado de compilación no acredita los casos anteriores. Los valores son metas de aceptación, no resultados medidos.

## Herramientas y formato

`python -m scripts.analyze_evidence HISTORICO.json --serial SERIAL.txt` compara IDs únicos; una intersección vacía da **No verificado**, nunca aprobado. Recortar serial y exportación a la misma ventana física con reloj sincronizado, declarar tiempo de drenaje y auditar QUEUE_DROP. El ACK del Shadow no acredita almacenamiento.

`python -m scripts.observe_storage --table TABLA --thing THING --aws-free-tier-verified` sondea lecturas consistentes. Iniciar antes del evento físico, con cola vacía; guardar cada salida y el reloj del ordenador sincronizado. Repetir diez veces. `latencyUpperBoundMs` usa la primera visibilidad observada, no el campo previo a PutItem. La herramienta heredada observa el primer evento posterior al inicio: aislar el evento y verificar su ID; no usarla para medir un evento arbitrario mezclado con otras publicaciones.

`python -m scripts.analyze_measurements .local/mediciones.csv` resume por métrica y condición:

```csv
metric,condition,run,durationMs,physical,evidence
```

Métricas: `voice_to_motor`, `storage_visibility`, `reconnection`, `pir_to_motor`, `level_to_rgb`, `wifi_association`, `portal_operator`, `report_freshness`. `physical=true` y una referencia de evidencia son necesarios para contar una muestra. No incluir una fila ficticia para completar el mínimo. Repeticiones duplicadas, tiempos negativos o no finitos se rechazan. El grupo debe verificar las referencias y la medición; rellenar CSV no prueba que ocurrió físicamente.

Para F08 cronometrar el mismo messageId en la primera lectura consistente y en la pantalla. Declarar intervalo de sondeo y error de reloj; primera visibilidad no es el instante exacto de PutItem. Cuando se use una cota, conservar también la última consulta que no contenía el registro y sus tiempos de inicio/fin. No usar `storedAtMs` como confirmación de escritura.
