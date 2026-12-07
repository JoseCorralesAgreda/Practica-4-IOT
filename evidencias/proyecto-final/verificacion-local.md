# Verificación local del Proyecto Final

## Parte 1 — portal y firmware, 5 diciembre 2026

- `python -m unittest discover -s tests`: 43 tests satisfactorios (dobles AWS).
- Ruff sobre `scripts/prepare_portal.py`: sin incidencias.
- PlatformIO `compile-check`: compilación satisfactoria con WiFiManager 2.0.17, ESP32 6.9.0 y credenciales **ficticias**. RAM estática 48 464 bytes (14,8 %); Flash 1 049 241 bytes (80,1 %). La pila de tarea, TLS y cola usan memoria dinámica adicional.
- Restauración de los cuatro documentos P3 comparada byte por byte con `a30706d`: coincide.
- No se cargó firmware ni se accedió a AWS/Alexa. Portal, memoria dinámica, mecanismos, reconexión y todas las métricas físicas: **No verificados**.

Estos resultados no son el informe final ni reemplazan los ensayos F01–F08.

## Parte 2 — datos y vinculación

- 60 tests Python satisfactorios: incluye autorización por código, expiración/aislamiento, paginación vacía, presupuestos, TTL, lista blanca, escritura atómica y mínimo de diez repeticiones temporales.
- Ruff: sin incidencias en backend, scripts, reports y tests.
- Paquete Alexa y plantilla generados localmente; cfn-lint sin errores sobre la plantilla preparada. Sin despliegue.
- Políticas nuevas son plantillas; el presupuesto estimado no verifica la elegibilidad actual de AWS.
- Dos cuentas Alexa reales, fila de permiso en AWS, extracción de datos del ESP32 y medidas de visibilidad: **No verificados**.

## Parte 3 — dashboard y herramientas de cierre, 5–6 diciembre 2026

- 66 tests Python satisfactorios, incluidos servidor de lectura y flujo completo local de exportación, con preservación del snapshot previo ante fallo.
- 11 pruebas JavaScript satisfactorias: filtros, zona UTC−4, TTL, duplicados, conteo de ciclos, huecos, frescura, descartes por arranque y secuencias históricas bajas.
- Chromium headless mediante Playwright: filtros por Thing/fechas, descarga, paginación, ventana vacía, conservación ante error, actualización y ancho móvil correctos. Sin errores de JavaScript. Se corrigió el MIME de `.mjs` en Windows a partir de esta prueba.
- Revisión visual de capturas de escritorio y móvil. Datos exclusivamente sintéticos; capturas locales ignoradas, no evidencia física.
- Herramienta de índice SHA-256 probada con duplicados y aplicada localmente a la carpeta histórica P4 sin modificar originales.
- No se actualizó la cuenta AWS ni la skill remota, no se cargó el ESP32 y no se generó un informe final. Falta ejecutar F01–F08 con la versión final y datos físicos.
