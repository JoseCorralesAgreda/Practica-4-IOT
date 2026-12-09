# Contratos de datos, vinculación y reportes

## Control y almacenamiento conservados

Estado remoto: el backend y almacenamiento se actualizaron el 6 de diciembre; véase [configuración aplicada](despliegue-aws.md). Esa evidencia corresponde a v4; la revisión local del motor DC usa v5 y aún no está desplegada. El modelo Alexa final sigue pendiente de importación/build.

El [contrato v5 del motor DC](motor-dc.md#contrato-v5-y-migración) conserva compatibilidad de lectura con el [histórico v4 P4](../practica4/contratos.md): Alexa escribe solo `desired`; el dispositivo informa observaciones o fases aplicadas en `reported`. motorEnabled describe ENA aplicado; no mide corriente, posición ni mililitros. Lambda almacenamiento no controla actuadores. Los nuevos reportes no tienen permiso de escribir tablas o Shadow.

Las consultas `ConsultarNivelIntent` y `ConsultarLedIntent` exigen `sampledAt` reciente (180 s), `levelReady` y `lowLevel` booleano. El nivel es puntual; rojo no bloquea dosis. `CambiarIntervaloIntent` valida entero de 5–86400 s y escribe `desired.cooldownSeconds` con versión del Shadow. `ConsultarIntervaloIntent` usa el valor aplicado en `reported`, nunca la orden pendiente. Modo y activación conservan concurrencia y deduplicación. Las pruebas del backend cubren estas diferencias.

## Alta de Things sin enumerarlos en Alexa

`VincularCodigoIntent`, slot `codigo: AMAZON.NUMBER`, recibe ocho dígitos sin cero inicial. Frase: «vincula con el código 12345678» (ejemplo ficticio). El backend consulta consistentemente un permiso en la tabla de vinculaciones existente:

| Atributo | Significado |
|---|---|
| `userId` | `pair#` + SHA-256 del código; no es un usuario Alexa |
| `authorizedUserId` | Cuenta Alexa concreta autorizada por el administrador |
| `thingName` | `thing` heredado o nombre con prefijo `ambientador-` |
| `expiresAt` | Unix segundos; validez de una hora en el generador local |

El código no es una prueba autónoma de propiedad: se valida también la cuenta autorizada. Se comprueba existencia del Thing y se guarda el vínculo con la clave del usuario real. El permiso puede reutilizarse por esa misma cuenta hasta vencer; no permite transferirlo a otro usuario. El vencimiento se verifica en código aunque DynamoDB no elimine la fila. No habilitar TTL sobre la tabla de vínculos sin revisar su impacto; eliminar permisos vencidos como mantenimiento autorizado.

Los vínculos existentes continúan funcionando. `ALLOW_LEGACY_BINDING=false` es el valor predeterminado de Lambda y de la plantilla: desactiva nuevas vinculaciones por nombre. El intent antiguo queda para explicar la migración, no para autorizar cualquier Thing conocido. Activarlo requiere una decisión explícita de operación y reduce las garantías de alta. Los tests P3/P4 ejercitan también ese modo de compatibilidad de forma explícita.

La plantilla propuesta permite el Thing heredado y `ambientador-*`, dentro de **la cuenta y región concretas del proyecto**. La política realmente desplegada se conservó más restringida: solo `thing` y `ambientador-dos`. Añadir otro Thing exige revisar explícitamente IAM, además de su permiso de usuario y certificado; no hace falta enumerarlo en el slot Alexa. No ampliar permisos a recursos ajenos. Esto no demuestra por sí solo aislamiento con dos cuentas reales: F02 sigue pendiente.

## Exportación de datos (RF17–RF18)

El exportador usa `Query`, PK exacta por Thing y SK entre `inicioMs#` y `finMs#~`. Son intervalos inclusivos UTC con milisegundos de 13 dígitos; la interfaz muestra America/La_Paz. Se consultan aparte filas con prefijo `0000000000000#` para calidad. Se recorren páginas vacías con cursor. Cada actualización vuelve a consultar la ventana para incluir registros antiguos publicados tarde por la cola.

Límites predeterminados globales: 100 páginas, 5000 filas, 20 unidades de lectura o 25 s, lo que ocurra primero; hasta 10 Things configurados, máximo siete días por ventana. Query pide hasta diez elementos por página, registra capacidad consumida y espacia lecturas para un máximo promedio objetivo de 1 RCU/s. Una solicitud en vuelo y sus reintentos pueden exceder el límite temporal o el presupuesto por una página; no son topes de facturación. Las otras cargas de la cuenta se consideran aparte.

Si un límite impide terminar, no se reemplaza el snapshot previo. `status.json` indica fallo. Reducir la ventana o revisar los límites tras verificar costos; no interpretar la exportación parcial como datos completos. Las consultas sin reloj también consumen presupuesto. Una ventana de siete días no se garantiza dentro de 25 s.

El JSON público `snapshot.json` contiene:

- `exportVersion=1`, `generatedAtMs`, `things`, `rangeStartMs`, `rangeEndMs`, `timezone`.
- `provenance`: `physical`, `synthetic` o `unverified`. Es una declaración del operador, respaldada por IDs/logs en evidencia; el programa no puede determinar si el objeto es físico.
- `complete`, `query` (páginas/unidades) y `quality` (inválidos, vencidos, duplicados y fuera de ventana).
- `records`: campos históricos conocidos y validados, sin claves, userId, activationId ni atributos arbitrarios.

Se excluyen vencidos por TTL, se deduplica por `(thingName,messageId)` y se rechazan tipos/coherencias inválidos. Los registros sin reloj se conservan para auditoría, sin asignarles fecha. El reemplazo es atómico; un error conserva el snapshot previo. Guardar exportaciones originales en evidencia antes de los siete días: el reporte operativo no reemplaza el archivo histórico.

La política del lector solo concede Query al ARN del histórico y claves de Things declaradas. Si se añaden Things, actualizar su autorización de lectura explícita. No se usan credenciales en navegador, API Gateway, índices adicionales ni servicios de visualización pagos.
