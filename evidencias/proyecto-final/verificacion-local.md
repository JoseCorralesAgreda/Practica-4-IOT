# Verificación local del Proyecto Final

## Parte 1 — portal y firmware, 5 diciembre 2026

- `python -m unittest discover -s tests`: 43 tests satisfactorios (dobles AWS).
- Ruff sobre `scripts/prepare_portal.py`: sin incidencias.
- PlatformIO `compile-check`: compilación satisfactoria con WiFiManager 2.0.17, ESP32 6.9.0 y credenciales **ficticias**. RAM estática 48 464 bytes (14,8 %); Flash 1 049 241 bytes (80,1 %). La pila de tarea, TLS y cola usan memoria dinámica adicional.
- Restauración de los cuatro documentos P3 comparada byte por byte con `a30706d`: coincide.
- No se cargó firmware ni se accedió a AWS/Alexa. Portal, memoria dinámica, mecanismos, reconexión y todas las métricas físicas: **No verificados**.

Estos resultados no son el informe final ni reemplazan los ensayos F01–F08.
