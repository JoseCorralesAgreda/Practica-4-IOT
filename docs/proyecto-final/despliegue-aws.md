# Configuración AWS del Proyecto Final

Actualización del 9 de diciembre: [sustitución por motor DC y contrato v5](motor-dc.md). Esta revisión está preparada localmente, sin despliegue. Las descripciones y verificaciones anteriores del servo se conservan como antecedentes y no certifican el nuevo montaje.

## Revalidación del 7 de diciembre de 2026

Comprobación realizada el 8 de diciembre UTC (7 de diciembre en Bolivia), con la sesión AWS del perfil `default`. Se regeneraron los archivos privados de conexión y paquetes en `.local/deployment/`. La comparación remota no encontró cambios de recursos, código Alexa ni variables de entorno; no fue necesario desplegar de nuevo.

- Plan consultado: `FREE`, `ACTIVE`, USD 119,93 de crédito y vencimiento el 7 de mayo de 2027. La consulta paginada devolvió `usage: []`; no equivale a consumo cero. Se volvió a comprobar antes de la prueba sintética.
- `ambientador-p4`: `UPDATE_COMPLETE`; regla habilitada y SQL coincidente; TTL `expiresAt` habilitado; fuente de almacenamiento en la plantilla desplegada coincidente.
- `secrets.h` existente conservado: Thing y endpoint coincidentes, certificado activo asociado al Thing. No se crearon certificados adicionales.
- Permisos exportados: IoT limitado al cliente y tópicos del Thing; backend Alexa limitado a los dos Things autorizados y la tabla de vinculaciones; invocación Alexa restringida al identificador de la skill.
- Prueba sintética: Shadow → regla → Lambda → DynamoDB correcta; registro observado a los 4394 ms, deduplicación confirmada y datos temporales eliminados. La invocación directa de bienvenida Alexa orienta a vinculación por código. No se accionó el dispositivo ni se modificaron vínculos.
- Exportador del dashboard conectado: consulta única de 15 minutos, cero filas y 1 RCU. No hay datos recientes con los que acreditar funcionamiento físico.
- Las 69 pruebas Python pasaron. Ambos entornos, `esp32doit-devkit-v1` y `compile-check`, compilaron correctamente con la instalación de PlatformIO en `%USERPROFILE%/.platformio/penv/Scripts/platformio.exe`; PlatformIO no está instalado en `.venv`. No se cargó la placa.

Los resultados detallados de esta ejecución están en `connection-state.json`, `update-plan.json`, `verification-result.json` y `smoke-result.json`, bajo `.local/deployment/`. `deployment-result.json` conserva el resultado del despliegue anterior y no acredita una nueva actualización.

Persisten los pendientes de la sección final: no existe ASK CLI ni perfil `.ask/cli_config` en este equipo, por lo que no se pudo importar/construir el modelo en Alexa Developer Console. El modelo y endpoint están preparados localmente. La carga de firmware, WiFi y las pruebas de voz y hardware requieren completar esa integración; esta revalidación no las sustituye.

## Despliegue anterior

Estado del 6 de diciembre de 2026 (7 de diciembre UTC). Ver [evidencia](../../evidencias/proyecto-final/aws-configuracion-2026-12-06.json). Esta configuración no constituye un informe final ni una validación física.

## Resultado

Se actualizaron `Alexa` y el código de almacenamiento del stack existente `ambientador-p4` en `us-east-2`. Se conservaron las tablas, sus datos, los vínculos multiusuario y la regla habilitada. Alexa tiene `ALLOW_LEGACY_BINDING=false`; las nuevas vinculaciones requieren código y usuario autorizado. El disparador de Lambda sigue restringido a la skill existente.

Se comprobó un plan FREE/ACTIVE con USD 119,93 de crédito, vencimiento 2027-05-07 y consulta paginada de uso vacía. La lista vacía no demuestra consumo cero ni garantiza disponibilidad futura. La estimación local corresponde a 2 h/día durante 30 días; no autoriza operación continua. Los scripts de despliegue y prueba vuelven a comprobar el plan y consumo. No se utilizaron consultas pagadas de Cost Explorer.

La regla coincide con `infra/history-rule.sql`, el código desplegado de almacenamiento coincide con el repositorio y el TTL `expiresAt` está habilitado. Se mantienen las capacidades y retenciones existentes: histórico 1 RCU/5 WCU, registros con TTL de siete días, logs de almacenamiento siete días y logs Alexa catorce días.

```mermaid
flowchart LR
    A[Modelo Alexa: importación pendiente] --> L[Lambda Alexa actualizada]
    L --> V[(Vinculaciones existentes)]
    L -->|desired| S[Device Shadow]
    E[ESP32: compilación local, carga pendiente] -->|reported / TLS| S
    S --> R[Regla IoT habilitada]
    R --> H[Lambda almacenamiento actualizada]
    H --> D[(DynamoDB histórico + TTL)]
    D --> Q[Exportador local acotado]
    Q --> W[Dashboard local]
```

## Archivos preparados

Los archivos de conexión reales se guardan bajo `.local/deployment/`, ignorado por Git:

| Archivo | Uso |
|---|---|
| `practica4-stack.json`, `alexa.zip` | Infraestructura y backend preparados y desplegados |
| `alexa-environment.json` | Variables reales de conexión; conservar otras variables remotas al actualizar |
| `alexa-role-policy.json`, `alexa-invoke-policy.json`, `iot-policy.json` | Exportaciones de permisos existentes |
| `reports-config.json`, `reports-read-policy.json` | Consulta del histórico y política limitada a Query del Thing |
| `interaction-model.es-ES.json`, `alexa-endpoint.json` | Modelo y endpoint para la consola Alexa, etapa development |
| `connection-state.json`, `update-plan.json`, `deployment-result.json` | Inspección, plan y resultado; una inspección posterior no sustituye al resultado de despliegue |
| `verification-result.json`, `smoke-result.json` | Verificación de configuración y prueba sintética |
| `backups/<fecha>/` | Paquete Alexa, configuración anterior y plantilla anterior para recuperación |

Al faltar `firmware/include/secrets.h`, se creó sin sobrescritura con un certificado adicional del Thing `thing`, activo y asociado a `AmbientadorThingPolicy`. Se verificaron coincidencias de Thing, endpoint y certificado. No se revocaron certificados anteriores. El respaldo privado está en `.local/device/`; nunca publicar esa carpeta, los encabezados locales ni binarios compilados. `portal_secrets.h` ya existía y se conservó.

## Repetir preparación y verificación

Ejecutar desde la raíz, usando la sesión AWS local autenticada. No ejecutar aprovisionamiento si `secrets.h` ya existe. Los programas no imprimen claves ni certificados.

```powershell
.venv/Scripts/python.exe scripts/prepare_deployment.py
.venv/Scripts/python.exe scripts/prepare_aws_connection.py
.venv/Scripts/python.exe -m scripts.deploy_existing_aws
# Revisar update-plan.json y estimación/consumo antes de aplicar.
.venv/Scripts/python.exe -m scripts.deploy_existing_aws --apply
.venv/Scripts/python.exe -m scripts.verify_aws_connection
.venv/Scripts/python.exe -m scripts.smoke_aws
```

El despliegue solo admite el conjunto de recursos existente y cambios en código/regla de histórico; preserva `EnableRule`. Usa RevisionId para no sobrescribir una actualización concurrente de Alexa. Si falla, revisar el estado de CloudFormation y `backups/` antes de repetir; no se promete rollback conjunto de CloudFormation y Alexa. Para recuperar Alexa, cargar el ZIP anterior y sus variables respaldadas; para almacenamiento, aplicar la plantilla respaldada conservando parámetros. No restaurar tablas ni escribir sobre vinculaciones.

El aprovisionamiento adicional usa `python -m scripts.provision_device_credentials` solo si falta el encabezado. Crea el certificado inicialmente inactivo, guarda la clave local, asocia permisos y activa al final. Si una etapa falla, revisar el respaldo privado y el estado del certificado antes de reintentar; no crear certificados repetidos ni borrar el anterior automáticamente.

## Dashboard

```powershell
.venv/Scripts/python.exe -m scripts.export_reports --config .local/deployment/reports-config.json --minutes 15 --provenance unverified --aws-free-tier-verified
.venv/Scripts/python.exe -m scripts.serve_reports
```

La consulta realizada terminó correctamente, consumió 1 RCU y devolvió cero filas en esa ventana. No se etiquetó como prueba física. El indicador de gratuidad declara la comprobación previa; no realiza dicha comprobación por sí mismo. No dejar consultas recurrentes ejecutándose sin supervisar el consumo.

## Pendientes para operación completa

1. Alexa Developer Console: seleccionar la skill indicada privadamente en `alexa-endpoint.json`, importar `interaction-model.es-ES.json` en es-ES, Save Model y Build Model; comprobar el endpoint Lambda indicado y habilitar Test en development. AWS login no autentica Alexa Developer Console. No hay perfil ASK CLI disponible en este equipo.
2. Con el montaje revisado, cargar el entorno real `esp32doit-devkit-v1` en la placa correcta y configurar WiFi mediante su portal. No cargar `compile-check`.
3. Realizar las pruebas fundamentales con dos cuentas, dosis por voz, PIR, nivel bajo sin bloqueo, reconexión y reporte de estado aplicado. Crear códigos únicamente con los usuarios Alexa reales autorizados; no se inventaron usuarios ni permisos de vinculación.
4. Medir latencia, integridad y operación sin Internet con el hardware; la prueba sintética no sustituye estas mediciones.

## Trazabilidad y límites de la prueba

RF10–RF11: recorrido sintético de una lectura hasta DynamoDB, observación a 4750 ms, deduplicación confirmada y eliminación de datos temporales; RF12 conserva pruebas locales de eventos, con validación física pendiente. Esa observación única no acredita percentiles ni integridad ≥99 %. RF1–RF9/RF14: backend desplegado y bienvenida por código comprobada por invocación directa; faltan modelo construido y pruebas de voz. RF16: credenciales locales y ambos entornos de firmware compilados; falta portal en hardware. RF17–RF18: exportación remota acotada comprobada, sin datos recientes; actualidad en pantalla pendiente. RF19 y métricas finales requieren sus pruebas físicas/documentales correspondientes.

Verificación local: 69 pruebas Python y 11 JavaScript correctas; Ruff y cfn-lint sin errores. `compile-check` y `esp32doit-devkit-v1` compilaron correctamente. El binario real ocupa 1.053.049 bytes de flash y 48.464 bytes de RAM estática; eso no mide memoria dinámica ni estabilidad física.

La comprobación de plan sigue las APIs oficiales [GetAccountPlanState](https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_freetier_GetAccountPlanState.html) y [GetFreeTierUsage](https://docs.aws.amazon.com/cli/latest/reference/freetier/get-free-tier-usage.html). Revisar nuevamente antes de nuevas activaciones; una alerta de presupuesto no garantiza gasto cero.
