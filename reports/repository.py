"""Query paginada y acotada. Nunca Scan; clientes inyectables para pruebas sin red."""

import time
from dataclasses import dataclass

from boto3.dynamodb.conditions import Key

from reports.exporter import validate_window


@dataclass(frozen=True)
class Limits:
    pages: int = 100
    records: int = 5000
    read_units: float = 20
    seconds: float = 25
    units_per_second: float = 1

    def __post_init__(self):
        if not 1 <= self.pages <= 1000 or not 1 <= self.records <= 50000:
            raise ValueError("Límites de páginas/registros inválidos")
        if not 0 < self.read_units <= 1000 or not 0 < self.seconds <= 300:
            raise ValueError("Presupuesto de lectura/duración inválido")
        if not 0 < self.units_per_second <= 1:
            raise ValueError("La lectura debe limitarse a un máximo de 1 RCU/s")


def query_window(
    table, things, start_ms, end_ms, limits=None, clock=time.monotonic, sleep=time.sleep
):
    """Reconsulta la ventana para admitir inserciones tardías de la cola offline.

    Los presupuestos se aplican al conjunto de Things y consultas sin reloj.
    Una llamada en vuelo puede consumir una página adicional al presupuesto.
    """
    limits = limits or Limits()
    validate_window(things, start_ms, end_ms)
    began = clock()
    rows, pages, units = [], 0, 0.0
    complete = True
    for thing in things:
        ranges = [
            Key("recordKey").between(f"{start_ms:013d}#", f"{end_ms:013d}#~"),
            Key("recordKey").begins_with("0000000000000#"),
        ]
        for key_range in ranges:
            cursor = None
            seen_cursors = set()
            while True:
                if (
                    pages >= limits.pages
                    or len(rows) >= limits.records
                    or units >= limits.read_units
                    or clock() - began >= limits.seconds
                ):
                    complete = False
                    return rows, {"complete": complete, "pages": pages, "readUnits": units}
                arguments = {
                    "KeyConditionExpression": Key("thingName").eq(thing) & key_range,
                    "ConsistentRead": False,
                    "Limit": min(10, limits.records - len(rows)),
                    "ReturnConsumedCapacity": "TOTAL",
                }
                if cursor:
                    arguments["ExclusiveStartKey"] = cursor
                result = table.query(**arguments)
                pages += 1
                consumed = float(result.get("ConsumedCapacity", {}).get("CapacityUnits", 0.5))
                units += consumed
                rows.extend(result.get("Items", []))
                cursor = result.get("LastEvaluatedKey")
                if cursor:
                    fingerprint = repr(sorted(cursor.items()))
                    if fingerprint in seen_cursors:
                        raise ValueError("Cursor de paginación repetido")
                    seen_cursors.add(fingerprint)
                remaining = limits.seconds - (clock() - began)
                sleep(max(0, min(consumed / limits.units_per_second, remaining)))
                if not cursor:
                    break
    return rows, {"complete": complete, "pages": pages, "readUnits": units}
