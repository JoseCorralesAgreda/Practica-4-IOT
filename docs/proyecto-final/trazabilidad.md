# Trazabilidad del código final y de las comprobaciones pendientes

No se usa un estado global APROBADO para confundir implementación con medición. El [plan inicial](../../plan-proyecto-final.md) conserva el diagnóstico original; esta tabla describe la implementación actual.

| Requisito | Implementación / documentación | Validación integrada |
|---|---|---|
| RF1 sensores | Ambientador.updateSensor y LevelIndicator.update; circuito P4 sin cambios | F01 pendiente en versión final |
| RF2 reportes del objeto | capture, TelemetryQueue, snapshots/eventos y esquema 4 | F01/F04 pendientes |
| RF3 delta/confirmación | onMessage, applyDesired y activationId persistente | F05 con orden offline pendiente |
| RF4 consultas sensores | ConsultarSensor/NivelIntent; frescura y tipos | Tests locales; F02 Alexa pendiente |
| RF5 control por desired | command y control de versiones del Shadow | Tests locales; F02/F03 físicos pendientes |
| RF6 consultas actuadores | ConsultarMotor/LedIntent; fases aplicadas, sin medición de posición | Tests locales; F02 pendiente |
| RF7 vínculo persistente | Tabla por userId; nuevos permisos temporales por código | Tests locales; persistencia real pendiente |
| RF8 multiusuario | Resolución consistente por cuenta en cada solicitud | Tests locales; dos cuentas reales pendientes |
| RF9 alta/cambio/baja | VincularCodigoIntent, DescribeThing, PutItem/DeleteItem | Tests locales; actualización remota pendiente |
| RF10 regla IoT | history-rule.sql, token igual a messageId, plantilla | Conservado; recorrido final físico pendiente |
| RF11 almacenar lecturas | validate_record/store_record, tipos/rangos/condición de no existencia | Tests y plantilla local; F04 pendiente |
| RF12 eventos/origen | Servo/RGB y voz/Edge | Tests; conteos físicos pendientes |
| RF13 lógica automática | PIR/intervalo y aviso nivel Edge, históricos analíticos en reportes | F03/F05 pendientes; no se añadió control nube |
| RF14 modo/parámetros | automatic/cooldownSeconds desired/reported, persistencia y voz | Tests; F02/F03 pendientes |
| RF15 | Sustituido por RF17; mockup P4 se conserva como histórico | No se entrega mockup como reporte final |
| RF16 portal | NetworkManager + WiFiManager 2.0.17, reapertura USB WIFI y persistencia | Compilación correcta; F07 físico pendiente |
| RF17 dashboard | reports/web; Thing/fechas, nivel, ciclos, calidad y descarga | JS/Chromium sintéticos; datos físicos nuevos pendientes |
| RF18 flujo de datos | reports/repository.py/exporter.py y scripts/export_reports.py; Query/IAM lectura | Tests y flujo local; actualidad real ≤45 s pendiente |
| RF19 observaciones | Matriz observaciones.md y herramientas correctivas | Correcciones locales trazadas; evidencias y cierre humano pendientes |

## Rúbrica y entrega

Informe (20 %): diseño/contratos/trazabilidad, código, pruebas y resultados deben coincidir. No hay informe final nuevo hasta culminar integración. Demo (20 %): portal en vivo, skill, Edge, reconexión y evento nuevo en dashboard. Construcción (20 %): fijación/cableado/alimentación/acceso USB reales. Defensa individual (40 %): dominio de todo el sistema y autoría auténtica, no reparto ficticio de commits.

Los [ocho escenarios](pruebas.md) concentran las pruebas manuales. Todos los RNF temporales permanecen No verificados hasta diez mediciones válidas con media/máximo; estabilidad exige ≥30 min. La compilación no prueba calibración, memoria dinámica bajo uso, estabilidad de fuente ni compatibilidad del sensor/recipiente.

Antes de desplegar o activar AWS se requiere verificar elegibilidad y consumo actual; ni el flag de la CLI ni el cálculo de RCU prueban gratuidad. Las políticas y paquetes están preparados localmente. No se ha hecho push ni modificado recursos remotos.
