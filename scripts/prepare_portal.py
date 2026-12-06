"""Genera una clave local de AP sin imprimirla ni sobrescribir archivos."""

import secrets
from pathlib import Path


def main():
    target = Path(__file__).resolve().parents[1] / "firmware/include/portal_secrets.h"
    try:
        with target.open("x", encoding="utf-8") as output:
            output.write(
                '#pragma once\nconstexpr char PORTAL_PASSWORD[] = "'
                + secrets.token_hex(12)
                + '";\n'
            )
    except FileExistsError:
        print("La configuración local ya existe; se conserva sin cambios.")
    else:
        print("Configuración local creada. Consultarla privadamente; no versionarla.")


if __name__ == "__main__":
    main()
