"""Contrato de snapshot público: lista blanca, procedencia y escritura atómica."""

import json
import math
import os
import re
import tempfile
from decimal import Decimal
from pathlib import Path

from boto3.dynamodb.types import TypeDeserializer

from backend.storage_function import validate_record

MAX_WINDOW_MS = 7 * 86400 * 1000


def validate_window(things, start_ms, end_ms):
    if (
        not isinstance(things, list)
        or not 1 <= len(things) <= 10
        or any(
            not isinstance(t, str) or not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}", t) for t in things
        )
        or len(set(things)) != len(things)
    ):
        raise ValueError("Se requieren de uno a diez Things únicos explícitos")
    if (
        type(start_ms) is not int
        or type(end_ms) is not int
        or not 1700000000000 <= start_ms <= end_ms <= 9999999999999
        or end_ms - start_ms > MAX_WINDOW_MS
    ):
        raise ValueError("Rango inválido: máximo siete días, con milisegundos UTC")


def plain(value):
    if isinstance(value, Decimal):
        if not value.is_finite() or value != int(value):
            raise ValueError("Solo se admiten números enteros del contrato")
        return int(value)
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Número no finito")
    return value


def load_rows(path):
    source = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if isinstance(source, dict) and source.get("complete") is False:
        raise ValueError("El archivo de origen declara una extracción incompleta")
    if isinstance(source, dict) and (source.get("LastEvaluatedKey") or source.get("NextToken")):
        raise ValueError("Exportación paginada incompleta; terminar la consulta primero")
    rows = source.get("Items", source.get("records")) if isinstance(source, dict) else source
    if not isinstance(rows, list) or len(rows) > 50000:
        raise ValueError("Se requiere una lista de hasta 50000 filas")
    decoder = TypeDeserializer()
    return [
        plain({k: decoder.deserialize(v) for k, v in row.items()})
        if isinstance(row.get("thingName"), dict)
        else plain(row)
        for row in rows
    ]


def snapshot(rows, things, start_ms, end_ms, now_ms, provenance, query_info):
    validate_window(things, start_ms, end_ms)
    if provenance not in ("physical", "synthetic", "unverified"):
        raise ValueError("Procedencia inválida")
    records, seen = [], {}
    quality = {"invalid": 0, "expired": 0, "duplicates": 0, "outside": 0}
    for raw in rows:
        try:
            row = plain(raw)
            stored = row["storedAtMs"]
            if type(stored) is not int or not 1700000000000 <= stored <= now_ms + 10000:
                raise ValueError("storedAtMs")
            clean = validate_record(
                {
                    "thingName": row["thingName"],
                    "reported": row,
                    "receivedAtMs": row["receivedAtMs"],
                },
                stored,
            )
            if (
                row["recordKey"] != clean["recordKey"]
                or type(row["expiresAt"]) is not int
                or row["expiresAt"] != clean["expiresAt"]
                or type(row["clockKnown"]) is not bool
                or row["clockKnown"] != clean["clockKnown"]
            ):
                raise ValueError("Metadatos incoherentes")
            if clean["expiresAt"] <= now_ms // 1000:
                quality["expired"] += 1
                continue
            if clean["thingName"] not in things or (
                clean["clockKnown"] and not start_ms <= clean["observedAtMs"] <= end_ms
            ):
                quality["outside"] += 1
                continue
            identity = (clean["thingName"], clean["messageId"])
            if identity in seen:
                if seen[identity] != clean:
                    raise ValueError("Mismo ID con contenido distinto")
                quality["duplicates"] += 1
                continue
            seen[identity] = clean
            records.append(clean)
        except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
            quality["invalid"] += 1
    records.sort(key=lambda row: (row["thingName"], row["recordKey"]))
    return {
        "exportVersion": 1,
        "generatedAtMs": now_ms,
        "things": things,
        "rangeStartMs": start_ms,
        "rangeEndMs": end_ms,
        "timezone": "America/La_Paz",
        "provenance": provenance,
        "complete": bool(query_info["complete"]) and quality["invalid"] == 0,
        "query": query_info,
        "quality": quality,
        "records": records,
    }


def atomic_json(path, document):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False, suffix=".tmp"
        ) as output:
            temp = Path(output.name)
            json.dump(document, output, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
            output.flush()
            os.fsync(output.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()
