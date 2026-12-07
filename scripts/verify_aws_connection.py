"""Verifica certificado y configuración sin mostrar secretos ni accionar el dispositivo."""

import hashlib
import json
import re
import ssl
from datetime import datetime, timezone

import boto3

from scripts.prepare_aws_connection import ROOT, save


def fingerprint(pem):
    return hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem.strip())).digest()


def main():
    directory = ROOT / ".local/deployment"
    state = json.loads((directory / "connection-state.json").read_text(encoding="utf-8"))
    session = boto3.Session(profile_name="default", region_name=state["region"])
    if session.client("sts").get_caller_identity()["Account"] != state["account"]:
        raise ValueError("Cuenta distinta de la preparada")
    iot = session.client("iot")
    endpoint = iot.describe_endpoint(endpointType="iot:Data-ATS")["endpointAddress"]
    secret_path = ROOT / "firmware/include/secrets.h"
    result = {"checkedAtUtc": datetime.now(timezone.utc).isoformat(),
              "secretsFilePresent": secret_path.exists(), "secretsModified": False,
              "physicalDeviceTested": False}
    if secret_path.exists():
        text = secret_path.read_text(encoding="utf-8")
        name = re.search(r'THING_NAME\[\]\s*=\s*"([^"]+)"', text)
        host = re.search(r'IOT_ENDPOINT\[\]\s*=\s*"([^"]+)"', text)
        pem = re.search(r'DEVICE_CERT\[\]\s*=\s*R"PEM\((.*?)\)PEM"', text, re.S)
        result["thingMatches"] = bool(name and name[1] == "thing")
        result["endpointMatches"] = bool(host and host[1] == endpoint)
        result["activeAttachedCertificateMatches"] = False
        if result["thingMatches"] and pem:
            for page in iot.get_paginator("list_thing_principals").paginate(thingName="thing"):
                for principal in page["principals"]:
                    certificate = iot.describe_certificate(
                        certificateId=principal.rsplit("/", 1)[-1]
                    )["certificateDescription"]
                    if (certificate["status"] == "ACTIVE"
                            and fingerprint(pem[1]) == fingerprint(certificate["certificatePem"])):
                        result["activeAttachedCertificateMatches"] = True
    cf = session.client("cloudformation")
    result["stackStatus"] = cf.describe_stacks(StackName="ambientador-p4")["Stacks"][0]["StackStatus"]
    rule = iot.get_topic_rule(ruleName="ambientador_p4_history")["rule"]
    result["ruleEnabled"] = not rule["ruleDisabled"]
    result["ruleSqlMatches"] = rule["sql"].strip() == (
        ROOT / "infra/history-rule.sql"
    ).read_text(encoding="utf-8").strip()
    result["historyTtl"] = session.client("dynamodb").describe_time_to_live(
        TableName=state["outputs"]["HistoryTableName"]
    )["TimeToLiveDescription"]
    deployed = cf.get_template(StackName="ambientador-p4")["TemplateBody"]
    if isinstance(deployed, str):
        deployed = json.loads(deployed)
    result["storageSourceMatches"] = (
        deployed["Resources"]["StorageFunction"]["Properties"]["Code"]["ZipFile"]
        == (ROOT / "backend/storage_function.py").read_text(encoding="utf-8")
    )
    save(directory, "verification-result.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
