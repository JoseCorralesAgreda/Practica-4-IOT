"""Prueba sintética acotada en un Shadow temporal; limpia únicamente sus propios datos."""

import json
import secrets
import time
from datetime import datetime, timezone

import boto3

from scripts.deploy_existing_aws import verify_free_plan
from scripts.prepare_aws_connection import ROOT, save


def main():
    directory = ROOT / ".local/deployment"
    state = json.loads((directory / "connection-state.json").read_text(encoding="utf-8"))
    environment = json.loads((directory / "alexa-environment.json").read_text(encoding="utf-8"))
    session = boto3.Session(profile_name="default", region_name=state["region"])
    account = session.client("sts").get_caller_identity()["Account"]
    if account != state["account"]:
        raise ValueError("Cuenta distinta de la preparada")
    verify_free_plan(session, account)
    token = secrets.token_hex(12)
    thing = "ambientador-smoke-" + token
    now = int(time.time() * 1000)
    reported = {
        "schemaVersion": 5, "messageId": f"p4-{token}-1",
        "observedAtMs": now, "publishedAtMs": now, "sampledAt": now // 1000,
        "presence": False, "pirReady": True, "automatic": False,
        "levelReady": True, "lowLevel": True, "ledColor": "red",
        "motorState": "idle", "motorEnabled": False,
        "motorPulseMs": 500, "motorRecoveryMs": 3000, "cyclesSinceBoot": 0,
        "uptimeSeconds": 1, "droppedRecords": 0, "cooldownSeconds": 300,
        "recordKind": "reading", "event": None,
    }
    key = {"thingName": thing, "recordKey": f"{now:013d}#{reported['messageId']}"}
    table = session.resource("dynamodb").Table(state["outputs"]["HistoryTableName"])
    shadow = session.client("iot-data", endpoint_url=environment["Variables"]["IOT_DATA_ENDPOINT"])
    client = session.client("lambda")
    result = {"checkedAtUtc": datetime.now(timezone.utc).isoformat(),
              "synthetic": True, "physicalDeviceUsed": False, "stored": False}
    try:
        shadow.update_thing_shadow(thingName=thing, payload=json.dumps({
            "state": {"reported": reported}, "clientToken": reported["messageId"]
        }).encode())
        for attempt in range(10):
            item = table.get_item(Key=key, ConsistentRead=True).get("Item")
            if item:
                result.update(stored=True, readAttempts=attempt + 1,
                              visibilityUpperBoundMs=int(time.time() * 1000) - now)
                break
            time.sleep(1)
        if not result["stored"]:
            raise RuntimeError("No se observó almacenamiento en la ventana de prueba")
        response = client.invoke(FunctionName=state["outputs"]["StorageFunctionName"],
                                 Payload=json.dumps({"thingName": thing,
                                                     "receivedAtMs": now,
                                                     "reported": reported}).encode())
        result["duplicate"] = json.loads(response["Payload"].read())["status"]
        if result["duplicate"] != "duplicate":
            raise RuntimeError("Falló la deduplicación")
        response = client.invoke(FunctionName="Alexa", Payload=json.dumps({
            "context": {"System": {
                "application": {"applicationId": environment["Variables"]["ALEXA_SKILL_ID"]},
                "user": {"userId": "synthetic-" + token},
            }}, "request": {"type": "LaunchRequest", "requestId": token},
        }).encode())
        if response.get("FunctionError"):
            raise RuntimeError("Error de ejecución de Alexa")
        speech = json.loads(response["Payload"].read())["response"]["outputSpeech"]["text"]
        if "código" not in speech:
            raise RuntimeError("Alexa no guía hacia la vinculación por código")
        result["alexaLaunchGuidesPairingByCode"] = True
    finally:
        shadow.delete_thing_shadow(thingName=thing)
        table.delete_item(Key=key)
        result["syntheticDataRemoved"] = not table.get_item(
            Key=key, ConsistentRead=True
        ).get("Item")
        save(directory, "smoke-result.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
