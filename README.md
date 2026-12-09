# Ambientador inteligente — Proyecto Final

Extensión del proyecto de la Práctica 3: ESP32 DOIT DEVKIT V1, PIR HC-SR501 y motor DC de 3 V mediante L298N, con **XKC-Y23A-NPN** y **RGB de cátodo común**. El LED se muestra verde con líquido a la altura del sensor y rojo con nivel bajo. **El aviso nunca bloquea la dosificación automática ni por voz.**

El sensor de líquido usa GPIO26 con **pull-up interno del ESP32 (`INPUT_PULLUP`)**, sin resistencia externa de señal. El RGB usa una resistencia de **220 Ω por color**. ENA va directamente a GPIO18, sin resistencia externa; este montaje requiere pruebas supervisadas y no garantiza motor deshabilitado durante reset. Ver el [montaje vigente del motor DC](docs/proyecto-final/motor-dc.md) y las conexiones históricas de sensores en [configuración P4](docs/practica4/configuracion.md).

Alexa conserva la vinculación de cada usuario con su Thing. Todos los comandos pasan por el Shadow. El ESP32 ejecuta las reglas locales y una nueva Lambda valida y registra lecturas y cambios de actuadores en DynamoDB, con origen e identificadores para deduplicación.

## Documentación vigente

- [Conexiones del circuito completo](docs/proyecto-final/conexiones-circuito.md): componentes, pinout, potencia, montaje seguro y procedimiento de prueba.

- [Motor DC, circuito y contrato v5](docs/proyecto-final/motor-dc.md): revisión local del 9 de diciembre; AWS/Alexa y montaje pendientes de actualización y prueba. Los registros de despliegue anteriores corresponden a la versión con servo.

- [Configuración AWS revalidada el 7 de diciembre](docs/proyecto-final/despliegue-aws.md): backends coincidentes con el proyecto, recorrido sintético hasta DynamoDB comprobado, exportador conectado y certificado local del ESP32 verificado. Pendientes: importar/build del modelo Alexa y cargar/probar el hardware.

- Proyecto Final: [configuración y portal WiFi](docs/proyecto-final/configuracion.md), [dashboard y cálculos](docs/proyecto-final/reportes.md), [contratos](docs/proyecto-final/contratos.md), [diseño](docs/proyecto-final/diseno.md), [pruebas](docs/proyecto-final/pruebas.md), [trazabilidad RF1–RF19](docs/proyecto-final/trazabilidad.md), [defensa](docs/proyecto-final/defensa.md) y [observaciones P4](docs/proyecto-final/observaciones.md). Las evidencias P4 siguientes son históricas y no certifican la versión final.

- [Informe técnico de la Práctica 4](docs/practica4/informe.md): desarrollo según rúbrica, resultados, circuito, diagramas, anexos y videos de evidencia.
- [Guía de ejecución de pruebas](docs/practica4/guia-ejecucion-pruebas.md) y [guía de defensa](docs/practica4/defensa.md).

- [Guía de estudio y decisiones](docs/practica4/guia.md): recorrido del código, alcance y reglas.
- [Diseño y diagramas](docs/practica4/diseno.md): bloques, circuito, clases, arquitectura, estados y secuencias.
- [Contratos de datos y Alexa](docs/practica4/contratos.md): Shadow, regla SQL, histórico, intents y consultas.
- [Montaje y despliegue](docs/practica4/configuracion.md): conexiones, preparación local y configuración AWS/Alexa.
- [Costos y seguridad](docs/practica4/costos-seguridad.md): consumo reproducible y condición de capa gratuita.
- [Pruebas fundamentales y trazabilidad](docs/practica4/pruebas.md): seis pruebas manuales integradas, métricas y rúbrica.
- [Mockups de reportes](docs/practica4/reportes.html): abrir en un navegador; datos ficticios y sin conexión a AWS.
- [Estado verificable](evidencias/practica4/estado.md): comprobaciones y resultados de la práctica.

El [informe de la Práctica 3](docs/informe.md) y sus guías se conservan como archivos históricos restaurados desde Git. La Práctica 4 dispone de su informe entregado y sus evidencias; las observaciones docentes se atienden por separado en la documentación del Proyecto Final.

**Registro AWS y evidencias del 24 de noviembre de 2026:** histórico desplegado, regla habilitada en `us-east-2`, Lambda Alexa actualizada, fotos físicas, nueve capturas Alexa, serial, CSV y dos videos. Consultar el [estado consolidado](evidencias/practica4/estado.md) y el [informe final](docs/practica4/informe.md).

## Uso

1. Vincular en la versión final: «vincula con el código 12345678» (ejemplo ficticio; solicitar el código privado autorizado). Los vínculos existentes se conservan; nuevas altas por nombre quedan desactivadas por defecto. El modelo y backend finales requieren actualización remota, aún pendiente.
2. Dosificar: «activa el ambientador»; pulso de 500 ms y recuperación libre de 3 s; calibración en `firmware/include/DcMotor.h`.
3. Control local: «activa el modo automático». Un nuevo flanco PIR dispara una dosis si el motor está libre y transcurrió el intervalo; no dosifica repetidamente por mantener el PIR alto.
4. Configurar: «cambia el intervalo a cinco segundos»; valores enteros de 5 a 86400 s. El valor inicial de depuración es 5 s; un intervalo ya guardado en la placa o presente en `desired` tiene prioridad. Para ajustarlo en una placa existente, usar la orden anterior y consultar el intervalo aplicado.
5. Consultar: «hay movimiento», «cuál es el nivel de fragancia», «de qué color está el led», «cuál es el estado del motor», «cuál es el modo actual» y «cuál es el intervalo».
6. «Desactiva el modo automático» impide nuevos ciclos PIR y deja terminar el actual. La voz sigue permitida con motor libre y puede saltarse el intervalo automático, pero nunca la recuperación de 3 s.

## Verificación local

El firmware tiene un entorno `compile-check` con secretos ficticios; no debe cargarse en placa. El entorno real requiere archivos locales ignorados y no sobrescribe `secrets.h`.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements-dev.txt platformio
./.venv/Scripts/python.exe -B -m unittest discover -s tests -v
./.venv/Scripts/python.exe -m ruff check backend scripts reports tests
./.venv/Scripts/python.exe -m platformio run -d firmware -e compile-check
node --test tests/test_dashboard.mjs
./.venv/Scripts/python.exe scripts/prepare_deployment.py
./.venv/Scripts/cfn-lint.exe .local/deployment/practica4-stack.json
./.venv/Scripts/python.exe scripts/estimate_usage.py
```

Dashboard: preparar una exportación siguiendo [la guía](docs/proyecto-final/configuracion.md#exportador-de-reportes), ejecutar `python -m scripts.serve_reports` y abrir `http://127.0.0.1:8765`. El navegador no consulta AWS ni escribe en el Shadow. No se incluyen datos de demostración como resultados físicos. La compilación, tests y navegador se registran en [verificación local](evidencias/proyecto-final/verificacion-local.md); integración hardware/AWS/Alexa y métricas finales permanecen pendientes. No se generó un informe final nuevo.

Si no existe `firmware/include/secrets.h`, copiar `secrets.example.h` a ese nombre y completar localmente. **Nunca sobrescribir un archivo de secretos existente ni publicarlo.** No subir firmware compilado: contiene las credenciales incorporadas.

La compilación no carga la placa. La preparación no despliega recursos ni actualiza Alexa. El sensor requiere un recipiente no metálico compatible con la fragancia: no atraviesa una lata de aerosol.
