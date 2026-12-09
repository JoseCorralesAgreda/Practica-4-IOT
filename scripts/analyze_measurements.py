"""Resume CSV de tiempos por métrica/condición; nunca aprueba menos de diez muestras."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

THRESHOLDS_MS = {
    "voice_to_servo": 5000,  # Histórico.
    "voice_to_motor": 5000,
    "storage_visibility": 5000,
    "reconnection": 30000,
    "pir_to_servo": 100,  # Histórico.
    "pir_to_motor": 100,
    "level_to_rgb": 1200,
    "wifi_association": 30000,
    "portal_operator": 120000,
    "report_freshness": 45000,
}


def summarize_measurements(rows):
    groups, seen = defaultdict(list), set()
    for row in rows:
        metric, condition, run = row["metric"], row["condition"], row["run"]
        if metric not in THRESHOLDS_MS or not condition or not run:
            raise ValueError("Métrica, condición o repetición inválidas")
        identity = metric, condition, run
        if identity in seen:
            raise ValueError("Repetición duplicada: no contar dos veces la misma medición")
        seen.add(identity)
        duration = float(row["durationMs"])
        if not math.isfinite(duration) or duration < 0:
            raise ValueError("Tiempo inválido")
        valid = row.get("physical") == "true" and bool(row.get("evidence"))
        groups[metric, condition].append((duration, valid))
    summary = []
    for (metric, condition), samples in sorted(groups.items()):
        valid = [duration for duration, ok in samples if ok]
        failed = sum(duration > THRESHOLDS_MS[metric] for duration in valid)
        status = "No verificado" if len(valid) < 10 else ("No cumple" if failed else "Cumple")
        summary.append(
            {
                "metric": metric,
                "condition": condition,
                "validRuns": len(valid),
                "excludedRuns": len(samples) - len(valid),
                "meanMs": mean(valid) if valid else None,
                "maximumMs": max(valid) if valid else None,
                "thresholdMs": THRESHOLDS_MS[metric],
                "failedRuns": failed,
                "status": status,
            }
        )
    return {
        "groups": summary,
        "note": "El grupo debe verificar procedencia física y evidencias; "
        "el CSV no demuestra por sí solo la veracidad de los tiempos.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8-sig", newline="") as source:
        result = summarize_measurements(list(csv.DictReader(source)))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
