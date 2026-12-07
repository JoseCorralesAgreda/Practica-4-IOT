# Atención de observaciones de la Práctica 4 (RF19)

Fuente: revisión docente `Revision_P4_Grupo_2.md`, facilitada en el espacio de trabajo anterior y leída durante esta conversación, sobre `a48fdb9`. Se conserva el informe evaluado. Esta matriz distingue código, pruebas locales y validación física; no convierte resultados históricos inconsistentes en aprobaciones nuevas.

| ID | Observación | Acción y evidencia prevista | Estado |
|---|---|---|---|
| O01 | RNF/APROBADO sin medición y conclusiones contradictorias | Estados finales derivados de evidencia; diez repeticiones temporales con media/máximo, no preescritura | Validación física pendiente |
| O02 | No se analizaron decisiones históricas Edge/Nube | [Reportes](reportes.md): antigüedad, secuencia baja ≥48 h sin huecos, uso y alternativas de alerta | Implementado/test local; resultados físicos pendientes |
| O03 | Thing enumerado en slot e IAM limita altas | Vinculación por código numérico, autorización por usuario y política de ámbito del proyecto; preservar vínculos existentes | Implementado/test local; despliegue y dos cuentas pendientes |
| O04 | Texto de IA y portada sin revisar | No generar informe final hasta medir; revisión humana del contenido y autoría | Pendiente del grupo |
| O05 | Configuración AWS sin capturas actuales | Guía de capturas sanitizadas de Thing, regla, tabla y roles | Evidencia AWS pendiente |
| O06 | Adaptación de skill poco explicada | [Contratos](contratos.md): consultas de nivel/color/intervalo, validación y desired/reported | Documentado y cubierto por tests |
| O07 | IDs serial/CSV no coinciden | Exportación paginada por ventana y cotejo de conjuntos; no verificado si no hay intersección | Herramientas listas; nueva ventana física pendiente |
| O08 | Pre-PutItem se confundió con latencia real | Sondeo consistente y análisis de diez muestras con límites de reloj | Herramientas listas; medición física pendiente |
| O09 | Log de 12 min 9 s presentado como 15 min | Ensayo final de al menos 30 min con serie completa e histórico visible | Hardware pendiente |
| O10 | Voz/reconexión no cronometradas; orden offline sin demostrar | Diez repeticiones por condición y desired emitido durante desconexión | Hardware/Alexa pendientes |
| O11 | No hay segundo usuario | Tests de aislamiento más prueba con dos cuentas reales, claramente separadas | Alexa pendiente |
| O12 | Mismo vídeo como evidencias distintas | `scripts/index_evidence.py`: índice con SHA-256 y detección de duplicados; no modifica originales | Implementado/test local; nuevas evidencias pendientes |
| O13 | Recomendaciones y análisis crítico insuficientes | Límites de cola, reloj, indicador binario, decisión Edge/histórico y extensiones justificadas en reportes/defensa | Documentado; conclusiones físicas y revisión humana pendientes |
| O14 | Informe P3 eliminado | Restaurado desde `a30706d` junto a sus guías, sin alterar contenido | Corregido localmente |
| O15 | Aporte individual no verificable | Tres commits temáticos solicitados por el grupo con identidad Git real; cada integrante debe estudiar y registrar sus propios aportes posteriores | No se simula autoría individual |

La presencia de commits generados en esta sesión no prueba que tres personas implementaron estas partes. Las pruebas con dobles AWS tampoco prueban reconocimiento Alexa, cuenta gratuita ni funcionamiento físico.
