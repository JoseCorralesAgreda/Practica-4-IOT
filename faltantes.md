# Faltantes reales para cerrar el Proyecto Final y alcanzar 16/16 en el Informe Técnico

**Proyecto:** Ambientador inteligente — Proyecto Final (`SIS-234`)  
**Última actualización:** 10 de diciembre de 2026 (revisión final del informe)  
**Fecha límite de entrega:** jueves 10 de diciembre de 2026, 17:45  
**Rúbrica oficial:** [Proyecto_final.md](Proyecto_final.md) (§§2–5)

---

## 1. Correcciones y avances ya completados (eliminados de la lista de pendientes)

Durante la intervención del 9 de diciembre y la continuación del 10 de diciembre se resolvieron y verificaron localmente los siguientes puntos:

1. **Alineación de código y prueba C++ del motor DC:** se restauró `DcMotor::kPulseMs = 500` en [firmware/include/DcMotor.h](firmware/include/DcMotor.h) y se añadió verificación explícita de constantes en [tests/firmware/test_dc_motor.cpp](tests/firmware/test_dc_motor.cpp). La compilación MSVC y todas las aserciones pasaron.
2. **Validación local de software y firmware:** `78 / 78` pruebas Python (`unittest`), `ruff` sin incidencias, `12 / 12` pruebas JavaScript (`node --test tests/test_dashboard.mjs`), `cfn-lint` con código de salida 0, PlatformIO SUCCESS para `esp32doit-devkit-v1`.
3. **Prueba de navegador Playwright (`tests/browser_dashboard.py`):** **APROBADA** en esta sesión (filtros, paginación, descarga, ventana vacía, manejo de error, actualización y móvil OK). Los datos son sintéticos; las capturas quedan en `.local/dashboard-tests/` y no constituyen evidencia física de RF17.
4. **Esquema eléctrico actualizado:** se creó [docs/proyecto-final/circuito.svg](docs/proyecto-final/circuito.svg).
5. **Casos de uso y diagramas completos:** se amplió [docs/proyecto-final/diseno.md](docs/proyecto-final/diseno.md) con los 10 casos de uso (`CU01–CU10`) y diagramas actualizados.
6. **Configuraciones y evidencias recuperadas y sanitizadas:** se creó [evidencias/proyecto-final/configuraciones-aws-sanitizadas.md](evidencias/proyecto-final/configuraciones-aws-sanitizadas.md) y se actualizaron [evidencias/proyecto-final/motor-dc-verificacion.md](evidencias/proyecto-final/motor-dc-verificacion.md), [docs/proyecto-final/observaciones.md](docs/proyecto-final/observaciones.md) (RF19) y [docs/proyecto-final/pruebas.md](docs/proyecto-final/pruebas.md) (`F01–F08` completos).
7. **Borrador integral de 9 secciones:** se generó [docs/proyecto-final/informe-borrador.md](docs/proyecto-final/informe-borrador.md) y se promovió a [docs/proyecto-final/informe.md](docs/proyecto-final/informe.md) como informe final entregable.
8. **Índice de evidencias (`scripts/index_evidence.py`):** ejecutado sobre `evidencias/proyecto-final/` con 5 archivos indexados, 0 grupos duplicados, manifiesto SHA-256 en `.local/evidence-final-index.json`.
9. **Observaciones cerradas:** `O06`, `O12` y `O14` cerradas como "Resuelto y verificado" en [docs/proyecto-final/observaciones.md](docs/proyecto-final/observaciones.md); `O04` actualizado.

---

## 2. Puntaje estimado del informe en su estado actual (Rúbrica §4.2)

> **Nota sobre archivo oficial:** `docs/proyecto-final/informe.md` constituye el informe final entregable con las nueve secciones exigidas. No se declara cerrado mientras falten validaciones físicas y remotas v5. No se eliminan etiquetas «No verificado» sin evidencia que permita cerrar la validación.

| Criterio (§4.2.2) | Puntaje estimado actual | Sustento observado | Deficiencia restante para **4 / 4** |
|---|---:|---|---|
| **1. Requerimientos, análisis y diseño** | **3 / 4** (*Satisfactorio*) | Contiene RF1–RF19, RNF medibles, CU01–CU10, `circuito.svg` y todos los diagramas UML/secuencias/estados/DynamoDB actualizados al motor DC. | Confirmar y cerrar físicamente los parámetros eléctricos hoy marcados como pendientes en circuito (`5V-EN` / 5 V lógicos del L298N `ZX-040` y `Vs` del `LM2596` bajo carga). |
| **2. Desarrollo e implementación (código y documentación)** | **3 / 4** (*Satisfactorio*) | Código ESP32 POO, `WiFiManager`, `DcMotor`, Lambdas, reportes y políticas sanitizadas verificados localmente tras corregir `kPulseMs = 500`. `tests/browser_dashboard.py` aprobado; `index_evidence` ejecutado; AWS autenticado y costo verificado (USD 0,00). | Desplegar contrato **v5** en AWS (bloqueado por SCP de organización `o-84vmi8mrje`), construir el modelo en Alexa Developer Console, completar capturas AWS v5 sanitizadas y cerrar RF19 tras pruebas físicas. |
| **3. Pruebas y validaciones** | **1 / 4** (*Necesita mejorar*) | Suites locales automatizadas ejecutadas (`78` Python, `12` JS, Ruff, C++ `DcMotor`, PlatformIO, `cfn-lint`, `browser_dashboard.py` aprobado, `index_evidence` ejecutado). | Falta ejecutar `F01–F08` en el objeto físico: ≥10 repeticiones con media y máximo de las 8 métricas, integridad por `messageId`, sesión continua ≥30 min, portal en placa y 2 cuentas Alexa reales. |
| **4. Resultados, conclusiones y recomendaciones** | **1 / 4** (*Necesita mejorar*) | Análisis crítico, límites técnicos y recomendaciones bien fundamentados en diseño. Resultados de ingeniería de software verificados (78/78 Python, 12/12 JS, C++, PlatformIO, ruff, cfn-lint, browser_dashboard, index_evidence, AWS autenticado y costo verificado USD 0,00). Restricción SCP documentada como impedimento remoto. | Faltan resultados cuantificables físicos, indicadores reales obtenidos en los reportes implementados desde DynamoDB y anexos físicos (fotos finales, videos, capturas reales). |
| **Total estimado (informe integral)** | **8 / 16** | **Nota ponderada: `(8 / 16) × 20 = 10,00 / 20`** | Completar las actividades físicas, AWS v5, Alexa y reportes reales descritas en §3 para alcanzar **16 / 16 (20,00 / 20)**. |

---

## 3. Actividades indispensables restantes (requieren intervención física o acceso externo)
### Paso A — Montaje físico terminado y validación eléctrica segura (Hardware + Construcción 20 %)

1. **Detección de hardware:** en esta sesión no se detectó ESP32 en puertos COM disponibles (PlatformIO `device list` sin dispositivos; WMI/.NET sin puertos serie activos). Se requieren:
   - Conectar el ESP32 DOIT DEVKIT V1 mediante USB y verificar detección del dispositivo.
   - Verificar que los controladores CH340 estén instalados para los puertos COM3/COM4 detectados como dispositivos PnP.

2. **Conectar y medir en banco (con potencia del motor desconectada al inicio):**
   - Comprobar con multímetro continuidad de **GND común** en estrella (`adaptador −`, `LM2596 IN−/OUT−`, `L298N GND`, `ESP32 GND`, `HC-SR501 GND`, `XKC GND`, cátodo RGB).
   - Identificar físicamente el jumper `5V-EN` del módulo L298N `ZX-040` y confirmar el origen de los **5 V lógicos** (sin unir nunca 5 V externos con el 5 V USB del ESP32).
   - Ajustar el `LM2596` sin motor conectado y luego medir `Vs` y tensión en bornes del motor `RF-510-18280` bajo carga (siempre ≤ 12 V DC), comprobando retorno mecánico libre sin bloqueos ni reinicios del ESP32.
   - Si el atomizador físico requiere calibrar `DcMotor::kPulseMs` a un valor distinto de `500 ms`, actualizar ese mismo valor en [firmware/include/DcMotor.h](firmware/include/DcMotor.h), [tests/firmware/test_dc_motor.cpp](tests/firmware/test_dc_motor.cpp), [docs/proyecto-final/motor-dc.md](docs/proyecto-final/motor-dc.md) e [infra/shadow-motor.example.json](infra/shadow-motor.example.json), y volver a correr las pruebas locales.

3. **Terminar acabado físico (§4.4):** fijar todos los módulos y el recipiente no metálico en una base/maqueta o carcasa ordenada, proteger cableado, dejar accesibles PIR, RGB, atomizador y puerto USB (para el comando `WIFI`) y tomar fotografías limpias en `evidencias/proyecto-final/`.
### Paso B — Renovar sesión AWS, desplegar v5 y actualizar Alexa Developer Console

1. **Autenticación AWS ya verificada el 10 de diciembre de 2026:** `aws sts get-caller-identity` exitoso (cuenta `679937333206`, región `us-east-1`). **No se requiere `aws login`.**

2. **Restricción SCP de organización (bloqueo remoto):** la organización `o-84vmi8mrje` aplica SCP `p-1ggdbyhc` que deniega explícitamente `iot:*`, `dynamodb:*`, `lambda:*` y `cloudformation:*`. Esto impide:
   - Desplegar cambios v5 en recursos existentes (`deploy_existing_aws --apply`)
   - Verificar conectividad con AWS IoT Core, DynamoDB, Lambda, CloudFormation
   - Ejecutar `verify_aws_connection`, `smoke_aws`
   - Importar/compilar modelo en Alexa Developer Console (requiere endpoint Lambda desplegado)

   **Se requiere intervención del administrador de la organización AWS** para levantar o ajustar el SCP `p-1ggdbyhc`, o proporcionar un rol con permisos efectivos para la cuenta `679937333206`. Hasta entonces, el despliegue v5 permanece bloqueado.

3. **Cuando se resuelva el SCP, ejecutar:**
   ```powershell
   ./.venv/Scripts/python.exe scripts/estimate_usage.py
   ./.venv/Scripts/python.exe scripts/prepare_deployment.py
   ./.venv/Scripts/cfn-lint.exe .local/deployment/practica4-stack.json
   ./.venv/Scripts/python.exe scripts/prepare_aws_connection.py
   ./.venv/Scripts/python.exe -m scripts.deploy_existing_aws
   # Revisar .local/deployment/update-plan.json y verificar Free Tier antes de aplicar:
   ./.venv/Scripts/python.exe -m scripts.deploy_existing_aws --apply
   ./.venv/Scripts/python.exe -m scripts.verify_aws_connection
   ./.venv/Scripts/python.exe -m scripts.smoke_aws
   ```

4. **Alexa Developer Console (`es-ES`):** importar [alexa/interaction-model.es-ES.json](alexa/interaction-model.es-ES.json), pulsar **Save Model** y **Build Model**, confirmar endpoint Lambda y habilitar pestaña **Test**. Generar códigos para **dos cuentas Alexa reales** con `scripts/prepare_pairing.py` e insertar solo `item` en `AmbientadorVinculaciones` (validez 1 hora).

5. **Cargar firmware real al ESP32** (con el puerto COM conectado; **nunca** cargar `compile-check`):
   ```powershell
   C:\Users\JOSEFRANZ\.platformio\penv\Scripts\platformio.exe run -d firmware -e esp32doit-devkit-v1 -t upload
   ```
   *Nota: no se detectó ESP32 en puertos COM disponibles en esta sesión.*

### Paso C — Ejecutar `F01–F08` con ≥10 repeticiones y sesión ≥30 min
1. **Ejecutar cada escenario de [docs/proyecto-final/pruebas.md](docs/proyecto-final/pruebas.md)** sobre el prototipo físico, guardando logs seriales sanitizados, capturas Alexa (2 cuentas) y video del portal WiFiManager (`F07`).
2. **Mediciones temporales obligatorias (≥10 muestras válidas cada una en `.local/mediciones.csv` y copia en `evidencias/proyecto-final/mediciones.csv`):**
   - `level_to_rgb` (`F01`), `voice_to_motor` (`F02`), `pir_to_motor` (`F03`), `storage_visibility` (`F04`, usando `scripts/observe_storage.py`), `reconnection` (`F05`), `wifi_association` y `portal_operator` (`F07`), y `report_freshness` (`F08`).
   - Procesar con: `./.venv/Scripts/python.exe -m scripts.analyze_measurements .local/mediciones.csv`
3. **Estabilidad ≥30 min (`F06`) e integridad por `messageId` (`F04`):**
   - Grabar serial continuo ≥30 min, exportar esa misma ventana desde DynamoDB y ejecutar:
     `./.venv/Scripts/python.exe -m scripts.analyze_evidence <HISTORICO.json> --serial <SERIAL.txt>`
   - Verificar consumo Free Tier antes y después de la sesión.

### Paso D — Capturar reportes reales, cerrar documentos y entregar
1. **Generar snapshot físico real y capturas del dashboard (`F08`):**
   ```powershell
   ./.venv/Scripts/python.exe -m scripts.export_reports --config reports/config.local.json --minutes 45 --refresh 30 --provenance physical --aws-free-tier-verified
   ./.venv/Scripts/python.exe -m scripts.serve_reports
   ```
   Abrir `http://127.0.0.1:8765`, probar filtros por Thing/fechas, guardar capturas reales (Reposición, Uso y Calidad) y copiar `reports/web/data/snapshot.json` (verificando que no contiene secretos) a `evidencias/proyecto-final/`.
2. **Indexar evidencias finales sin duplicados:**
   `./.venv/Scripts/python.exe -m scripts.index_evidence evidencias/proyecto-final | Out-File -Encoding utf8 .local/evidence-final-index.json`
3. **Cerrar documentación oficial:**
   - Actualizar en [docs/proyecto-final/circuito.svg](docs/proyecto-final/circuito.svg) los valores medidos de `Vs` y `5 V` lógicos del L298N.
   - Re-ejecutar `tests/browser_dashboard.py` fuera de sandbox (o tras revisar permisos de `.local/dashboard-tests/`).
   - Cerrar `O01–O15` en [docs/proyecto-final/observaciones.md](docs/proyecto-final/observaciones.md) con sus evidencias reales.
   - Completar las tablas vacías de resultados/indicadores/anexos en [docs/proyecto-final/informe-borrador.md](docs/proyecto-final/informe-borrador.md), eliminar el aviso de borrador y las etiquetas `No verificado`, revisar manualmente cifras y redacción, y guardarlo como **`docs/proyecto-final/informe.md`**.
4. **Commits individuales y envío:** registrar commits auténticos desde las cuentas GitHub de los tres integrantes, realizar push autorizado, ensayar la demo/defensa de 20 minutos ([docs/proyecto-final/defensa.md](docs/proyecto-final/defensa.md)) y subir el enlace al LMS-UCB antes del **jueves 10 de diciembre de 2026 a las 17:45**.
