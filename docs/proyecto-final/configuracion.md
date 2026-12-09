# Configuración del Proyecto Final

La revisión local del 9 de diciembre usa motor DC y contrato v5; su despliegue y validación física están pendientes. La configuración AWS histórica fue actualizada y verificada el 6 de diciembre: consultar [despliegue y pendientes](despliegue-aws.md). Esta guía no certifica carga del ESP32 ni pruebas físicas.

## Firmware y portal (RF16)

Montaje revisado: ENA directo a GPIO18, sin resistencia de 10 kΩ y sin jumper ENA; RGB con una resistencia de 220 Ω por color. Seguir la secuencia de alimentación y las limitaciones de arranque/reset de la [guía del circuito](motor-dc.md). El firmware no garantiza ENA bajo antes de inicializarse.

Se conserva la placa `esp32doit-devkit-v1`, los pines de sensores/RGB de la Práctica 4; el motor usa ENA18, IN1 19 e IN2 25 según el [nuevo circuito](motor-dc.md). No se añade un pulsador: el USB existente proporciona la reapertura mediante `WIFI` seguido de Enter en el monitor de 115200 baudios. No mantener BOOT al arrancar ni modificar conexiones para este procedimiento.

1. Conservar el archivo local `firmware/include/secrets.h`. Si no existe, prepararlo privadamente desde `secrets.example.h` con identidad/certificados del dispositivo. No publicarlo. La red WiFi ya no se compila en él.
2. Ejecutar `python scripts/prepare_portal.py`. Genera una contraseña aleatoria de AP en `firmware/include/portal_secrets.h`, ignorado por Git, sin imprimirla ni sobrescribir archivos. Consultarla solo en el editor local.
3. Compilar con `pio run -d firmware -e esp32doit-devkit-v1`. Cargar en placa únicamente con sus secretos reales y después de comprobar el montaje. La carga y las mediciones físicas quedan pendientes.
4. Sin credenciales guardadas se abre `Ambientador-XXXXXX`; si falla una conexión, se abre después de 30 s. Conectarse usando la contraseña del archivo local. Si el portal no aparece automáticamente, visitar `http://192.168.4.1` desde ese AP.
5. Introducir SSID y contraseña en el portal WiFiManager. Al conectar, se cierra el AP; las credenciales persisten entre reinicios. Si son incorrectas, corregirlas mientras el portal permanece abierto.
6. Para cambiar de red sin reprogramar: enviar `WIFI` por USB. No se borran certificados, modo, intervalo, activationId ni vinculación Alexa. El puerto debe estar libre para abrir el monitor.

El portal tiene un límite de 180 s; si sigue sin red, se reintenta su apertura después de otros 30 s. No registrar ni compartir el tráfico de configuración, el contenido del encabezado local o el binario compilado. WiFiManager tiene depuración desactivada y el firmware no imprime credenciales.

El entorno `pio run -d firmware -e compile-check` compila con plantillas ficticias sin tocar `secrets.h`. **No cargar ese binario**: solo comprueba C++ y bibliotecas; no acredita TLS ni funcionamiento AWS. WiFiManager está fijado a 2.0.17 y la plataforma ESP32 a 6.9.0.

## Conservación de documentos

Se restauraron `docs/informe.md`, `docs/configuracion.md`, `docs/pruebas.md` y `docs/defensa.md` byte por byte desde `a30706d`; son documentos históricos de P3. El informe entregado de P4 no se sobrescribe. Las correcciones de cumplimiento se registran en [observaciones](observaciones.md).

## Preparar la vinculación por código

1. Identificar privadamente el `context.System.user.userId` real de cada cuenta de prueba y el Thing asignado. No registrar el cuerpo completo de peticiones ni publicar los identificadores personales.
2. Crear `.local/pairing-request.json` con `authorizedUserId` y `thingName`. Ejecutar `python -m scripts.prepare_pairing .local/pairing-request.json`.
3. El generador deja un archivo privado en `.local/pairing/` con el código y el objeto `item`. No lo imprime ni escribe AWS. Tras verificar elegibilidad/consumo y con autorización para cambios remotos, el administrador guarda **solo `item`** en la tabla existente de vinculaciones, con condición `attribute_not_exists(userId)` para no reemplazar un permiso existente si hubiera colisión. Si falla esa condición, generar otro código. El código se entrega privadamente a la cuenta autorizada y vence en una hora.
4. Empaquetar con `python scripts/prepare_deployment.py`; preparar las variables desde `backend/environment.example.json` e IAM desde `infra/lambda-role-policy.template.json`, sustituyendo región/cuenta/nombres. Conservar disparador ASK restringido a la skill. No subir las plantillas con `REEMPLAZAR` sin resolver.
5. Importar/build del modelo es-ES y actualizar backend con el paquete, bajo autorización de despliegue. Probar en Test con dos cuentas. Las invocaciones directas de Lambda no sustituyen esa prueba.

El backend remoto ya fue actualizado con vinculación por código. Quedan pendientes la importación/build del modelo en Alexa y las pruebas con cuentas reales. Los vínculos guardados siguen siendo válidos y todos los comandos resuelven al usuario en cada solicitud.

## Exportador de reportes

Desde la raíz, con `.venv` y dependencias de `backend/requirements-dev.txt` instaladas:

```powershell
# Procesar un JSON ya exportado, sin tocar AWS. Indicar fechas de esa sesión.
.venv/Scripts/python.exe -m scripts.export_reports --input .local/history.json --thing thing --start 2026-12-05T10:00:00-04:00 --end 2026-12-05T10:30:00-04:00 --provenance unverified
```

Para datos remotos, copiar `reports/config.example.json` a `reports/config.local.json`, completar tabla/región/Things y configurar una identidad local temporal con la política `infra/reports-read-policy.template.json`. Verificar la oferta, vencimiento, uso agregado actual y estimación con `python scripts/estimate_usage.py`. El indicador siguiente **declara una comprobación humana, no consulta ni garantiza gratuidad**:

```powershell
.venv/Scripts/python.exe -m scripts.export_reports --config reports/config.local.json --minutes 15 --refresh 30 --provenance physical --aws-free-tier-verified
```

Usar `physical` solo con el ESP32 y una sesión identificable; dejar `unverified` si no existe evidencia. El modo local también excluye TTL vencido; los archivos de P4 de noviembre ya no son muestras operativas actuales. No modificar sus fechas para hacerlos pasar por datos nuevos.

El exportador crea `reports/web/data/snapshot.json` y `status.json`, ignorados por Git. Para capturas y datasets de entrega, copiar explícitamente los archivos sanitizados a `evidencias/proyecto-final/` con fecha/versión/procedencia. Detener con Ctrl+C al acabar; no dejar polling permanente.

El 6 de diciembre se verificaron plan/consumo y una consulta remota acotada del exportador (cero filas recientes, 1 RCU). Véase [evidencia y límites](despliegue-aws.md). Si una comprobación futura no puede verificar elegibilidad, utilizar únicamente entrada local.
