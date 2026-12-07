# Pruebas del Proyecto Final

No reutilizar los estados APROBADO del informe P4. Toda medición temporal final requiere al menos diez repeticiones válidas, media y máximo. Registrar errores, condiciones, versión, UTC, Thing e identificadores. Hardware, AWS y Alexa permanecen **No verificados** hasta adjuntar evidencia nueva.

| Caso | Procedimiento fundamental | Criterio/evidencia |
|---|---|---|
| F01 | Nivel suficiente/bajo con servo funcionando y PIR estabilizado | Rojo/verde correctos; diez tiempos nivel→color, meta ≤1,2 s |
| F02 | Vincular, consultar, cambiar modo/intervalo, activar y desvincular con dos usuarios | Aislamiento; diez tiempos voz→servo, meta ≤5 s |
| F03 | PIR, intervalo, voz y nivel bajo en ambos modos | Sin superposición; aviso no bloquea; diez tiempos Edge, meta ≤100 ms |
| F04 | Capturar serial e histórico de la misma ventana, deduplicar y sondear | Integridad ≥99 % por ID; diez latencias de visibilidad, meta ≤5 s |
| F05 | Desconectar, enviar desired, reconectar; reiniciar y llenar cola en ensayo controlado | Diez recuperaciones, meta ≤30 s; no repetir activationId; declarar pérdidas |
| F06 | Sistema completo durante ≥30 min | Sin reinicios/bloqueos; datos de toda la sesión en dashboard; costo verificado |
| F07 | Portal sin credenciales, red nueva, contraseña errónea, reinicio y USB WIFI | Persistencia y reapertura sin flashear; diez asociaciones válidas, meta ≤30 s; configurar con operador ≤120 s |
| F08 | Dashboard, filtros, datos nuevos, error y ausencia de datos | Diez medidas visibilidad→pantalla; meta ≤45 s; sin datos ficticios en evidencia |

Para F07: compilar/cargar con secretos reales, abrir monitor 115200 y enviar `WIFI` con fin de línea. La red AP y contraseña se consultan privadamente. Verificar continuidad del ciclo servo mientras se guarda una contraseña incorrecta y mientras el portal expira. Registrar heap libre y estabilidad con TLS/portal. No fotografiar contraseñas.

El entorno `compile-check` solo usa certificados ficticios y no debe cargarse. Un resultado de compilación no acredita los casos anteriores. Los valores son metas de aceptación, no resultados medidos.
