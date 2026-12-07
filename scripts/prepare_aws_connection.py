"""Inspecciona recursos existentes y prepara conexiones privadas sin desplegar."""

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import boto3

ROOT = Path(__file__).resolve().parents[1]


def save(directory, name, value):
    """Escribe JSON únicamente en el directorio local de trabajo."""
    (directory / name).write_text(
        json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8"
    )


def prepare(session, directory):
    """Obtiene nombres reales sin leer claves, certificados ni vínculos personales."""
    identity = session.client("sts").get_caller_identity()
    free = session.client("freetier", region_name="us-east-1")
    plan = free.get_account_plan_state()
    usage = []
    for page in free.get_paginator("get_free_tier_usage").paginate():
        usage.extend(page.get("freeTierUsages", []))
    stack = session.client("cloudformation").describe_stacks(
        StackName="ambientador-p4"
    )["Stacks"][0]
    outputs = {item["OutputKey"]: item["OutputValue"] for item in stack["Outputs"]}
    function = session.client("lambda").get_function_configuration(FunctionName="Alexa")
    variables = function["Environment"]["Variables"]
    endpoint = session.client("iot").describe_endpoint(
        endpointType="iot:Data-ATS"
    )["endpointAddress"]
    region = session.region_name
    if variables["IOT_REGION"] != region:
        raise ValueError("La región de Alexa no coincide con la sesión")
    if variables["IOT_DATA_ENDPOINT"].removeprefix("https://") != endpoint:
        raise ValueError("El endpoint existente no coincide con IoT Core")
    environment = {key: variables[key] for key in (
        "IOT_REGION", "IOT_DATA_ENDPOINT", "BINDINGS_TABLE", "ALEXA_SKILL_ID"
    )}
    environment["ALLOW_LEGACY_BINDING"] = "false"
    directory.mkdir(parents=True, exist_ok=True)
    save(directory, "alexa-environment.json", {"Variables": environment})
    reports = json.loads((ROOT / "reports/config.example.json").read_text(encoding="utf-8"))
    reports.update(region=region, table=outputs["HistoryTableName"])
    save(directory, "reports-config.json", reports)
    policy = (ROOT / "infra/reports-read-policy.template.json").read_text(encoding="utf-8")
    policy = policy.replace("REGION", region).replace("ACCOUNT_ID", identity["Account"])
    policy = policy.replace("HISTORY_TABLE", outputs["HistoryTableName"])
    save(directory, "reports-read-policy.json", json.loads(policy))
    role_name = function["Role"].rsplit("/", 1)[-1]
    role_policy = session.client("iam").get_role_policy(
        RoleName=role_name, PolicyName="AmbientadorAccess"
    )["PolicyDocument"]
    save(directory, "alexa-role-policy.json", role_policy)
    iot_policy = session.client("iot").get_policy(policyName="AmbientadorThingPolicy")
    save(directory, "iot-policy.json", json.loads(iot_policy["policyDocument"]))
    invoke_policy = session.client("lambda").get_policy(FunctionName="Alexa")
    save(directory, "alexa-invoke-policy.json", json.loads(invoke_policy["Policy"]))
    shutil.copyfile(ROOT / "alexa/interaction-model.es-ES.json",
                    directory / "interaction-model.es-ES.json")
    save(directory, "alexa-endpoint.json", {
        "skillId": environment["ALEXA_SKILL_ID"], "stage": "development",
        "locale": "es-ES", "endpoint": {"uri": function["FunctionArn"]},
        "interactionModel": "alexa/interaction-model.es-ES.json",
        "status": "prepared_not_applied_to_alexa",
    })
    plan.pop("ResponseMetadata", None)
    save(directory, "connection-state.json", {
        "checkedAtUtc": datetime.now(timezone.utc).isoformat(),
        "account": identity["Account"], "region": region,
        "stackStatus": stack["StackStatus"], "outputs": outputs,
        "freeTierPlan": plan, "freeTierUsage": usage,
        "lambdaRevision": function["RevisionId"],
        "lambdaCodeSha256": function["CodeSha256"],
        "deploymentPerformed": False,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="default")
    parser.add_argument("--region", default="us-east-2")
    args = parser.parse_args()
    session = boto3.Session(profile_name=args.profile, region_name=args.region)
    prepare(session, ROOT / ".local/deployment")
    print("Conexiones preparadas en .local/deployment; no se modificaron recursos.")


if __name__ == "__main__":
    main()
