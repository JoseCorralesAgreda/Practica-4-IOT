# Configuración del Proyecto Final

Esta guía describe código local. No certifica carga del ESP32, conexión AWS ni pruebas físicas.

## Firmware y portal (RF16)

Se conserva la placa `esp32doit-devkit-v1`, los pines de la Práctica 4 y el significado del RGB. No se añade un pulsador: el USB existente proporciona la reapertura mediante `WIFI` seguido de Enter en el monitor de 115200 baudios. No mantener BOOT al arrancar ni modificar conexiones para este procedimiento.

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
