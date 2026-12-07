# Evidencias del Proyecto Final

Por ahora hay [verificación local](verificacion-local.md). No se han producido nuevas mediciones físicas, capturas AWS ni pruebas Alexa de la versión final. Las evidencias P3/P4 se conservan en sus carpetas.

Para cada ensayo F01–F08 registrar: fecha/ventana UTC, Thing o alias consistente, firmware/commit, condiciones, responsable real, ruta de evidencia y resultado medido. Todo RNF temporal necesita diez repeticiones, media y máximo. El ensayo estable debe cubrir al menos 30 min de datos y serial de la misma sesión. Usar “No verificado” si falta la medición.

Guardar serial original sanitizado, exportación completa del histórico de esa ventana, CSV de medidas, resumen y capturas. Los datos con TTL deben archivarse antes de vencer. No cambiar las fechas de datos antiguos para aparentar actualidad. Diferenciar ciclos de prueba con mecanismo desacoplado de atomización real en el manifiesto del ensayo.

Plantilla de manifiesto por sesión:

```text
testId:
startedAtUtc:
endedAtUtc:
thingAlias:
firmwareCommit:
operator:
physicalSetup:
networkCondition:
serialPath:
historyPath:
measurementsPath:
result: No verificado
limitations:
```

Detectar duplicados antes de publicar:

```powershell
.venv/Scripts/python.exe -m scripts.index_evidence evidencias/proyecto-final | Out-File -Encoding utf8 .local/evidence-final-index.json
```

El índice contiene ruta, tamaño y SHA-256. No guardar su salida dentro de la carpeta indexada para evitar autoindexación cambiante. Archivos con igual hash no deben presentarse como ensayos distintos. Un hash no demuestra veracidad física; complementar con condiciones y IDs. Las capturas de Playwright en `.local/dashboard-tests` son sintéticas y no forman parte de este expediente físico.
