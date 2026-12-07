"""Prepara un permiso local de vinculación; no escribe en AWS ni imprime el código."""

import argparse
import hashlib
import json
import re
import secrets
import time
from pathlib import Path


def prepare(request, now):
    user = request.get("authorizedUserId")
    thing = request.get("thingName")
    if not isinstance(user, str) or not user.startswith("amzn1.ask.account.") or len(user) > 1024:
        raise ValueError("authorizedUserId debe ser el usuario real de Alexa")
    if not isinstance(thing, str) or not re.fullmatch(
        r"(?:thing|ambientador-[A-Za-z0-9_-]{1,116})", thing
    ):
        raise ValueError("Thing fuera del ámbito del proyecto")
    code = str(10_000_000 + secrets.randbelow(90_000_000))
    return code, {
        "userId": "pair#" + hashlib.sha256(code.encode("ascii")).hexdigest(),
        "authorizedUserId": user,
        "thingName": thing,
        "expiresAt": now + 3600,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path, help="JSON privado con usuario autorizado y Thing")
    args = parser.parse_args()
    code, item = prepare(json.loads(args.request.read_text(encoding="utf-8-sig")), int(time.time()))
    destination = Path(__file__).resolve().parents[1] / ".local/pairing"
    destination.mkdir(parents=True, exist_ok=True)
    # Archivo privado único; el código no entra en consola, Git ni logs.
    path = destination / f"grant-{secrets.token_hex(6)}.json"
    with path.open("x", encoding="utf-8") as output:
        json.dump({"code": code, "item": item}, output, indent=2)
    print("Permiso preparado en .local/pairing. Consultarlo privadamente; no desplegado.")


if __name__ == "__main__":
    main()
