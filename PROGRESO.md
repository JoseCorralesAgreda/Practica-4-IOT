# PROGRESO — Proyecto Final SIS-234 (Ambientador Inteligente)

Estado inicial recibido de Antigravity (9 de diciembre de 2026): borrador integral `docs/proyecto-final/informe-borrador.md` con 9 secciones; estimación 8/16 (Req/diseño 3/4, Implementación 3/4, Pruebas 1/4, Resultados 1/4). 78/78 Python, 12/12 JS, C++ DcMotor (kPulseMs=500), PlatformIO SUCCESS, ruff limpio, cfn-lint 0.

## Actividades completadas (esta sesión)
- `tests/browser_dashboard.py`: **APROBADO** (filtros, paginación, descarga, ventana vacía, manejo de error, actualización, móvil OK; datos sintéticos, no evidencia física).
- `scripts/index_evidence.py`: ejecutado sobre `evidencias/proyecto-final/`, 5 archivos indexados, 0 grupos duplicados, manifiesto SHA-256 en `.local/evidence-final-index.json`.
- `docs/proyecto-final/observaciones.md`: O06, O12, O14 cerrados como "Resuelto y verificado"; O04 actualizado.
- `docs/proyecto-final/informe.md`: promovido desde borrador, secciones 3.4, 3.5, 4.1, 4.2, 5.1, 6, 7, 8, 9 actualizadas con estado verificado.
- **AWS autenticado el 10 dic:** `aws sts get-caller-identity` exitoso (cuenta `679937333206`, región `us-east-1`, rol `AccountFullAccessRole`).
- **Capa gratuita verificada:** consumo diciembre USD 0,00 vía AWS Cost Explorer; cuenta FREE/ACTIVE, crédito USD 119,93.
- **Restricción SCP detectada:** organización `o-84vmi8mrje`, SCP `p-1ggdbyhc` deniega `iot:*`, `dynamodb:*`, `lambda:*`, `cloudformation:*`. Bloquea despliegue v5 y acceso remoto AWS.
- **PlatformIO recompilado:** SUCCESS (6,35 s · RAM 14,7 % · Flash 79,7 %).
- No se detectó ESP32 en puertos COM disponibles para carga de firmware.

## Resultados de pruebas (esta sesión)
- Python `unittest discover -s tests -v`: **78/78 OK** (0,732 s)
- JS `node --test tests/test_dashboard.mjs`: **12/12 OK** (179 ms)
- Browser Playwright `tests/browser_dashboard.py`: **APROBADO**
- PlatformIO `esp32doit-devkit-v1`: **SUCCESS**
- AWS Cost Explorer: USD 0,00 (dic 1–11)

## Pendientes (requieren intervención física o acceso AWS autorizado)
- F01–F08 en objeto físico: mediciones temporales ≥10 repeticiones, integridad por messageId, sesión ≥30 min, portal WiFiManager, 2 cuentas Alexa reales
- Despliegue AWS v5: bloqueado por SCP de organización; se requiere intervención del administrador de AWS o rol con permisos efectivos
- Capturas físicas, fotos de montaje, video portal, dashboard con datos reales
- `informe.md`: etiquetas "No verificado" se mantienen honestamente donde falta evidencia

## Bloqueos
- **SCP de AWS:** `p-1ggdbyhc` deniega iot/dynamodb/lambda/cloudformation. No se puede desplegar v5 ni acceder a DynamoDB/IoT Core/Lambda desde CLI. Requiere intervención del administrador de la organización AWS.
- **Hardware físico:** no se detectó ESP32 en puertos COM. No se pueden ejecutar mediciones físicas F01–F08, sesión ≥30 min ni pruebas en placa.

## Entrega (revisión final 10 dic 2026)
- Informe final: `docs/proyecto-final/informe.md` — 9 secciones completas, revisado, referencias y tablas verificadas.
- Estimación final: Req/diseño 3/4, Implementación 3/4, Pruebas 1/4, Resultados 1/4 → 8/16 (10,00/20).
- Etiquetas «No verificado» mantenidas honestamente donde falta evidencia física/remota.

## Actividades indispensables que requieren intervención humana
1. **Resolver restricción SCP de AWS:** solicitar al administrador de la organización `o-84vmi8mrje` que levante o ajuste SCP `p-1ggdbyhc` para permitir `iot:*`, `dynamodb:*`, `lambda:*`, `cloudformation:*` en cuenta `679937333206`, o proporcionar rol con permisos efectivos. Luego ejecutar: `scripts/prepare_deployment.py`, `cfn-lint .local/deployment/practica4-stack.json`, `scripts/deploy_existing_aws --apply`, `scripts.smoke_aws`.
2. **Conectar ESP32 físico** a puerto USB y cargar firmware: `platformio run -d firmware -e esp32doit-devkit-v1 -t upload` (nunca `compile-check`).
3. **Ejecutar F01–F08** con ≥10 repeticiones cada métrica temporal; comandos: `scripts/analyze_measurements .local/mediciones.csv`, `scripts/analyze_evidence HISTORICO.json --serial SERIAL.txt`.
4. **Importar/compilar `alexa/interaction-model.es-ES.json`** en Alexa Developer Console (es-ES), probar con 2 cuentas reales.
5. **Ejecutar estabilidad F06 ≥30 min**, integridad por messageId, generar `snapshot.json` físico con `scripts.export_reports --config reports/config.local.json --minutes 45 --refresh 30 --provenance physical --aws-free-tier-verified`.
6. **Tomar fotos de montaje, video portal WiFiManager, capturas Alexa (2 cuentas),** copiar evidencias a `evidencias/proyecto-final/` y reindexar con `scripts.index_evidence`.
7. **Cerrar O01–O15** en `observaciones.md` con evidencias reales, revisar humanamente `informe.md` (O04), commits individuales de los 3 integrantes, push autorizado, envío de enlace al LMS-UCB antes del 10 dic 2026 17:45.
