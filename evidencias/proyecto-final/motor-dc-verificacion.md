# Verificación local del motor DC — 9 diciembre 2026

Revisión posterior solicitada: retirada del pull-down externo de 10 kΩ de ENA y RGB con 220 Ω por color. Solo cambian diseño, instrucciones de montaje y comentario del controlador; no cambian lógica, tiempos ni contratos. Las pruebas siguientes no demuestran comportamiento eléctrico durante reset. El montaje sin polarización externa requiere potencia del motor desconectada al arrancar/programar/apagar y supervisión; no protege frente a un reinicio inesperado con potencia conectada. Validación física pendiente.

Esta revisión sustituye el servo por motor DC mediante L298N. No es un informe final ni evidencia física. Se conservan intactos informes y registros de las prácticas anteriores.

## Comprobado localmente

- `python -B -m unittest discover -s tests`: 78 pruebas satisfactorias, con dobles AWS. Incluyen compatibilidad v4/v5, validación estricta de estado/ENA/tiempos, transiciones, nivel bajo, exportación mixta, consultas Alexa y órdenes exclusivamente desired.
- `node --test tests/test_dashboard.mjs`: 12 pruebas satisfactorias. Pulso motor contado al pasar powered→recovering, compatibilidad servo, deduplicación y cero ciclos por recuperación inicial.
- Chromium mediante `tests/browser_dashboard.py`: datos sintéticos mezclados v4/v5; filtros, descarga, paginación, ventana vacía, conservación ante error, actualización y pantalla móvil satisfactorios. Capturas locales ignoradas; no son evidencia física.
- `python -m ruff check backend scripts reports tests`: sin incidencias.
- `python scripts/prepare_deployment.py` y `cfn-lint .local/deployment/practica4-stack.json`: paquetes locales preparados y plantilla válida. Regla IoT preparada para v4/v5. Sin despliegue.
- PlatformIO `run -d firmware -e compile-check`: compilación satisfactoria, con certificados ficticios y sin ESP32Servo. RAM estática: 48 276 bytes (14,7 %). Flash: 1 041 273 bytes (79,4 %). No se cargó la placa.
- Controlador C++ real `DcMotor.cpp` compilado y ejecutado con MSVC, reloj/GPIO simulados de `tests/firmware`: límites de 499/500 ms y 2999/3000 ms, rechazo durante ocupación, salida libre sin inversión, recuperación desde apagado efectivo si loop llega tarde, reinicio y desbordamiento de millis. Todos los asserts pasaron. Esto valida lógica, no tolerancia temporal ni corriente del hardware.

Para repetir la prueba C++ con un compilador de escritorio, incluir primero `tests/firmware` y luego `firmware/include`; compilar `tests/firmware/test_dc_motor.cpp` junto a `firmware/src/DcMotor.cpp`, sin definir NDEBUG. MSVC: `/EHsc /std:c++17`; GCC/Clang: `-std=c++17`. Guardar objetos/ejecutable en una carpeta local ignorada. No incluir el Arduino.h simulado en la compilación ESP32.

## Pendiente

- Montaje y alimentación: salida del LM2596, tensión en motor bajo carga, corriente disponible del adaptador, corriente del motor y alimentación de 5 V de la lógica del módulo.
- Medición eléctrica del pulso, retorno mecánico, tiempos entre activaciones, pruebas PIR/nivel/RGB, reset y funcionamiento durante fallos de red.
- Elegibilidad y consumo actuales de capa gratuita. No se consultó ni modificó AWS para esta revisión.
- Actualizar y probar Lambda Alexa, almacenamiento, regla IoT y firmware real, con dos cuentas y evidencia del dispositivo. Las pruebas locales y las evidencias remotas anteriores no certifican este cambio.
- Calibración final de `DcMotor::kPulseMs`; 500 ms sigue siendo el valor inicial solicitado.
