"""Exporta histórico a JSON local. AWS exige verificación de gratuidad del operador."""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from reports.exporter import atomic_json, load_rows, snapshot, validate_window
from reports.repository import Limits, query_window

ROOT = Path(__file__).resolve().parents[1]


def epoch_ms(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("La fecha debe incluir zona horaria")
    return int(parsed.timestamp() * 1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="Exportación JSON local, sin acceso AWS")
    source.add_argument("--config", type=Path, help="Configuración local de tabla y Things")
    parser.add_argument("--thing", action="append", help="Repetir por Thing en modo local")
    parser.add_argument("--start", type=epoch_ms)
    parser.add_argument("--end", type=epoch_ms)
    parser.add_argument("--minutes", type=int, default=15, help="Ventana móvil si no hay fechas")
    parser.add_argument("--refresh", type=int, default=0, help="0 una vez; mínimo 30 segundos")
    parser.add_argument(
        "--provenance", choices=["physical", "synthetic", "unverified"], default="unverified"
    )
    parser.add_argument("--aws-free-tier-verified", action="store_true")
    args = parser.parse_args()
    if args.refresh != 0 and not 30 <= args.refresh <= 3600:
        parser.error("refresh debe ser 0 o entre 30 y 3600")
    if not 1 <= args.minutes <= 7 * 24 * 60:
        parser.error("minutes fuera de rango")
    if (args.start is None) != (args.end is None):
        parser.error("start y end se indican juntos")
    table, config = None, {}
    if args.config:
        if not args.aws_free_tier_verified:
            parser.error("Verificar elegibilidad/consumo de la cuenta y declarar el indicador AWS")
        config = json.loads(args.config.read_text(encoding="utf-8-sig"))
        things = config["things"]
        limits = Limits(**config.get("limits", {}))
        end = args.end if args.end is not None else int(time.time() * 1000)
        start = args.start if args.start is not None else end - args.minutes * 60000
        validate_window(things, start, end)
        import boto3
        from botocore.config import Config

        table = boto3.resource(
            "dynamodb",
            region_name=config["region"],
            config=Config(connect_timeout=3, read_timeout=5, retries={"total_max_attempts": 2}),
        ).Table(config["table"])
    else:
        things = args.thing or []
    destination = ROOT / "reports/web/data"
    try:
        while True:
            started = time.monotonic()
            now = int(time.time() * 1000)
            end = args.end if args.end is not None else now
            start = args.start if args.start is not None else end - args.minutes * 60000
            validate_window(things, start, end)
            try:
                if table is not None:
                    rows, info = query_window(table, things, start, end, limits)
                else:
                    rows, info = (
                        load_rows(args.input),
                        {"complete": True, "pages": 0, "readUnits": 0},
                    )
                document = snapshot(
                    rows, things, start, end, int(time.time() * 1000), args.provenance, info
                )
                # No sustituir una exportación buena con datos incompletos o inválidos.
                if not document["complete"]:
                    raise ValueError(
                        "Extracción incompleta: reducir ventana o revisar límites/datos"
                    )
                atomic_json(destination / "snapshot.json", document)
                atomic_json(destination / "status.json", {"ok": True, "attemptedAtMs": now})
                print(
                    f"Exportación completa: {len(document['records'])} filas; "
                    f"lectura={info['readUnits']:.2f} RCU. Procedencia: {args.provenance}."
                )
            except Exception as error:
                # No incluir respuesta AWS, config ni datos del usuario en los errores públicos.
                atomic_json(
                    destination / "status.json",
                    {
                        "ok": False,
                        "attemptedAtMs": now,
                        "error": "No se pudo completar la extracción; se conserva la anterior.",
                    },
                )
                print(
                    f"Extracción fallida ({type(error).__name__}); revisar configuración y límites."
                )
                if not args.refresh:
                    raise SystemExit(1) from None
            if not args.refresh:
                break
            time.sleep(max(0, args.refresh - (time.monotonic() - started)))
    except KeyboardInterrupt:
        print("Actualización detenida; se conserva la última exportación.")


if __name__ == "__main__":
    main()
