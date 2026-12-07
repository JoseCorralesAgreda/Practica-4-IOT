"""Actualiza exclusivamente el stack y Lambda existentes, con respaldo y Free Tier."""

import argparse
import base64
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

import boto3

from scripts.prepare_aws_connection import ROOT, save


def verify_free_plan(session, account):
    """Falla cerrado para planes no gratuitos; nunca interpreta ausencia como cero."""
    free = session.client("freetier", region_name="us-east-1")
    plan = free.get_account_plan_state()
    if (plan.get("accountId") != account
            or plan.get("accountPlanType") != "FREE"
            or plan.get("accountPlanStatus") != "ACTIVE"
            or plan["accountPlanExpirationDate"] <= datetime.now(timezone.utc)
            or float(plan["accountPlanRemainingCredits"]["amount"]) <= 0):
        raise ValueError("No se pudo verificar un plan gratuito activo con crédito")
    usage = []
    for page in free.get_paginator("get_free_tier_usage").paginate():
        usage.extend(page.get("freeTierUsages", []))
    for offer in usage:
        limit = float(offer.get("limit", 0))
        if limit > 0 and max(float(offer.get("actualUsageAmount", 0)),
                             float(offer.get("forecastedUsageAmount", 0))) >= limit:
            raise ValueError("Una oferta alcanza su límite; revisar consumo antes de desplegar")
    plan.pop("ResponseMetadata", None)
    return {"plan": plan, "usage": usage}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--profile", default="default")
    args = parser.parse_args()
    directory = ROOT / ".local/deployment"
    state = json.loads((directory / "connection-state.json").read_text(encoding="utf-8"))
    session = boto3.Session(profile_name=args.profile, region_name=state["region"])
    account = session.client("sts").get_caller_identity()["Account"]
    if account != state["account"]:
        raise ValueError("La cuenta cambió desde la preparación")
    free = verify_free_plan(session, account)
    cf = session.client("cloudformation")
    template = json.loads((directory / "practica4-stack.json").read_text(encoding="utf-8"))
    existing = cf.get_template(StackName="ambientador-p4")["TemplateBody"]
    if isinstance(existing, str):
        existing = json.loads(existing)
    # Este procedimiento no crea, elimina ni reemplaza infraestructura.
    if set(existing["Resources"]) != set(template["Resources"]):
        raise ValueError("Cambió el conjunto de recursos: requiere revisar el plan")
    changed = [name for name in existing["Resources"]
               if existing["Resources"][name] != template["Resources"][name]]
    if set(changed) - {"StorageFunction", "HistoryRule"}:
        raise ValueError("El plan modifica recursos fuera de código/regla de histórico")
    client = session.client("lambda")
    function = client.get_function(FunctionName="Alexa")
    config = function["Configuration"]
    payload = (directory / "alexa.zip").read_bytes()
    code_hash = base64.b64encode(hashlib.sha256(payload).digest()).decode()
    environment = dict(config["Environment"]["Variables"])
    prepared = json.loads((directory / "alexa-environment.json").read_text(encoding="utf-8"))
    environment.update(prepared["Variables"])
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    result = {"checkedAtUtc": timestamp, "account": account, "freeTier": free,
              "stackResourcesChanged": changed,
              "alexaCodeChanged": config["CodeSha256"] != code_hash,
              "alexaEnvironmentChanged": environment != config["Environment"]["Variables"],
              "applied": False}
    save(directory, "update-plan.json", result)
    if not args.apply:
        print(json.dumps({key: result[key] for key in (
            "stackResourcesChanged", "alexaCodeChanged", "alexaEnvironmentChanged"
        )}))
        return
    backup = directory / "backups" / timestamp
    backup.mkdir(parents=True)
    save(backup, "stack.json", existing)
    save(backup, "alexa-configuration.json", config)
    # La URL firmada y el contenido de la configuración nunca se imprimen.
    with urllib.request.urlopen(function["Code"]["Location"], timeout=30) as response:
        (backup / "alexa.zip").write_bytes(response.read())
    if changed:
        cf.update_stack(
            StackName="ambientador-p4", TemplateBody=json.dumps(template),
            UsePreviousTemplate=False, Capabilities=["CAPABILITY_IAM"],
            Parameters=[{"ParameterKey": "EnableRule", "UsePreviousValue": True}],
        )
        cf.get_waiter("stack_update_complete").wait(StackName="ambientador-p4")
    if result["alexaCodeChanged"]:
        client.update_function_code(FunctionName="Alexa", ZipFile=payload,
                                    RevisionId=config["RevisionId"])
        client.get_waiter("function_updated_v2").wait(FunctionName="Alexa")
    if result["alexaEnvironmentChanged"]:
        latest = client.get_function_configuration(FunctionName="Alexa")
        client.update_function_configuration(
            FunctionName="Alexa", Environment={"Variables": environment},
            RevisionId=latest["RevisionId"],
        )
        client.get_waiter("function_updated_v2").wait(FunctionName="Alexa")
    final = client.get_function_configuration(FunctionName="Alexa")
    if final["CodeSha256"] != code_hash or final["LastUpdateStatus"] != "Successful":
        raise RuntimeError("No se confirmó el paquete final de Alexa")
    result.update(applied=True, alexaCodeSha256=code_hash)
    save(directory, "deployment-result.json", result)
    print("Actualización confirmada; respaldo privado y resultado en .local/deployment.")


if __name__ == "__main__":
    main()
