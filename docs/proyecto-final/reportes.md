# Reportes implementados: uso, cálculos y límites

## Abrir el dashboard

1. Preparar una exportación con la [guía de configuración](configuracion.md#exportador-de-reportes), desde JSON local o AWS con gratuidad previamente verificada.
2. En otra terminal ejecutar desde la raíz:

```powershell
.venv/Scripts/python.exe -m scripts.serve_reports
```

3. Abrir `http://127.0.0.1:8765`. El servidor solo expone los archivos del dashboard y sus dos JSON; rechaza escritura y rutas privadas. No usar un servidor sobre la raíz del repositorio. No abrir `index.html` con `file://`: los módulos y fetch requieren HTTP.
4. Seleccionar Thing y fechas/horas en Bolivia (UTC−4), pulsar **Aplicar filtros**. **Última ventana** vuelve a seguir las nuevas exportaciones. Para fechas fuera de lo exportado se necesita ejecutar otra consulta; el navegador no tiene acceso AWS.
5. Detener servidor y exportador con Ctrl+C al terminar. El dashboard no necesita instalación npm, recursos externos ni Internet para mostrar un JSON local.

El dashboard no incluye datos ficticios por defecto. Si no hay snapshot muestra “sin exportación”; si hay un error conserva la última versión válida y avisa. No presenta una consulta fallida como cero eventos. `physical` es una declaración del operador, no un detector automático de procedencia.

## Reporte 01: reposición

Nivel suficiente/bajo, edad de la última lectura válida, descensos verde→rojo y cronología. La lectura válida más reciente **del período** no siempre es el estado actual: después de 180 s se advierte que no es reciente. El sensor es binario y no representa porcentaje o volumen. Los inicios off→red se cuentan aparte; no prueban un descenso. El gráfico conserva estado solo hasta el siguiente registro o 180 s; después aparece gris, sin inventar continuidad.

Decisión: con lectura reciente baja, inspeccionar depósito y reponer si corresponde. Si no hay lecturas recientes, revisar conectividad antes de inferir nivel. El aviso nunca bloquea dosificación automática o por voz.

## Reporte 02: uso

Conteo de pulsos motor powered→recovering (v5) y ciclos históricos servo returning→idle (v4), por origen voz/Edge, barras por hora, modo e intervalo aplicados y tabla paginada de eventos. La recuperación inicial no cuenta; no se cuentan las tres fases como tres dosis ni se suman contadores acumulativos `cyclesSinceBoot`. Los filtros afectan tarjetas, gráficos, tabla y descarga.

Decisión: comparar períodos equivalentes y ajustar intervalo mediante Alexa si hay actividad automática excesiva. No se atribuye un número de personas, cantidad de fragancia o eficacia del ambientador a un conteo de ciclos. La tabla muestra el ID para relacionar cada evento con serial y DynamoDB.

## Histórico y decisiones Edge/Nube

La respuesta a PIR y nivel se conserva en Edge: no depende de Internet y el nivel bajo solo avisa. Las decisiones que requieren histórico se calculan sobre datos DynamoDB en el lector local:

- **Ausencia de datos recientes:** la pantalla avisa por antigüedad. No distingue una caída de red de un equipo apagado o una falla de exportación; el estado de extracción se muestra por separado.
- **Nivel bajo prolongado:** se identifica una secuencia de lecturas bajas que cubre al menos 48 h, con separaciones ≤180 s y sin cambio de arranque. Se muestra como observaciones históricas, no como medición continua. Un hueco, arranque o lectura suficiente reinicia la secuencia. Una ventana corta no puede descartar que existiera nivel bajo antes.
- **Tendencia de uso:** ciclos por hora y origen orientan una comparación; la decisión humana cambia desired a través de Alexa.

No se añade una Lambda de control ni un sondeo permanente para avisos: supondría ejecución/costo adicional y requeriría resolver falsos positivos, ventanas incompletas y destinatarios. El dashboard solo avisa mientras se consulta; no envía notificaciones. Una extensión real podría crear alertas de mantenimiento con historial completo, autorización y evaluación de costo. No hace falta añadir eventos `nube` ficticios.

## Calidad y actualización

La pantalla muestra registros sin reloj, huecos, arranques, descartes máximos por arranque, TTL y duplicados excluidos. Los registros de reloj desconocido no se atribuyen a un día ni se usan para frescura. Los descartes son contadores acumulados observados; no equivalen a pérdida exclusiva de la ventana.

Exportador: cada 30 s en modo demo; navegador: cada 5 s. Meta de actualidad: ≤45 s desde visibilidad DynamoDB hasta pantalla; **pendiente de diez mediciones físicas**. Si la consulta es grande, no cabe en el presupuesto o hay error, no se garantiza esa meta; reducir ventana y medir. `generatedAtMs` significa fin de exportación, no fecha de lectura del sensor ni confirmación de PutItem.

La descarga filtrada incluye `browserFirstSeen`: primera aparición de cada ID en la sesión de ese navegador, registrada al renderizar. Sirve para correlación con un observador externo; no es una latencia por sí sola. Cambiar filtros o abrir otra pestaña cambia qué IDs se observan y cuándo. Los relojes y la frecuencia de sondeo deben constar en las mediciones.

## Validación reproducible de software

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests
node --test tests/test_dashboard.mjs
.venv/Scripts/python.exe -m pip install -r tests/requirements-browser.txt
.venv/Scripts/python.exe -m playwright install chromium
.venv/Scripts/python.exe tests/browser_dashboard.py
```

La prueba de navegador intercepta JSON **sintético**, no escribe AWS y no cambia el dataset del usuario. Comprueba filtros, paginación, descarga, ventana vacía, conservación ante error, actualización y ancho móvil. Guarda capturas sintéticas en `.local/dashboard-tests/`, ignoradas por Git. Esas capturas no acreditan RF17 con el dispositivo físico.
