"""Crea credenciales adicionales del Thing existente; jamás sobrescribe secrets.h."""

import json
import ssl
import urllib.request
from datetime import datetime, timezone

import boto3

from scripts.deploy_existing_aws import verify_free_plan
from scripts.prepare_aws_connection import ROOT, save


def main():
    destination = ROOT / "firmware/include/secrets.h"
    if destination.exists():
        raise FileExistsError("secrets.h ya existe; se conserva sin cambios")
    directory = ROOT / ".local/deployment"
    state = json.loads((directory / "connection-state.json").read_text(encoding="utf-8"))
    session = boto3.Session(profile_name="default", region_name=state["region"])
    account = session.client("sts").get_caller_identity()["Account"]
    if account != state["account"]:
        raise ValueError("Cuenta distinta de la preparada")
    verify_free_plan(session, account)
    iot = session.client("iot")
    iot.describe_thing(thingName="thing")
    iot.get_policy(policyName="AmbientadorThingPolicy")
    endpoint = iot.describe_endpoint(endpointType="iot:Data-ATS")["endpointAddress"]
    with urllib.request.urlopen(
        "https://www.amazontrust.com/repository/AmazonRootCA1.pem", timeout=30
    ) as response:
        root_ca = response.read().decode("ascii")
    ssl.PEM_cert_to_DER_cert(root_ca.strip())
    # Crear INACTIVE: si falla la preparación, no queda una identidad utilizable.
    certificate = iot.create_keys_and_certificate(setAsActive=False)
    private_directory = ROOT / ".local/device"
    private_directory.mkdir(parents=True, exist_ok=True)
    credential_path = private_directory / (certificate["certificateId"] + ".json")
    with credential_path.open("x", encoding="utf-8") as output:
        json.dump(certificate, output, indent=2, default=str)
    content = '#pragma once\n// Credenciales locales: no publicar ni mostrar.\n'
    content += 'constexpr char THING_NAME[] = "thing";\n'
    content += f'constexpr char IOT_ENDPOINT[] = "{endpoint}";\n'
    for name, value in (("ROOT_CA", root_ca), ("DEVICE_CERT", certificate["certificatePem"]),
                        ("PRIVATE_KEY", certificate["keyPair"]["PrivateKey"])):
        content += f'constexpr char {name}[] = R"PEM(\n{value.strip()}\n)PEM";\n'
    with destination.open("x", encoding="utf-8") as output:
        output.write(content)
    iot.attach_policy(policyName="AmbientadorThingPolicy", target=certificate["certificateArn"])
    iot.attach_thing_principal(thingName="thing", principal=certificate["certificateArn"])
    iot.update_certificate(certificateId=certificate["certificateId"], newStatus="ACTIVE")
    save(directory, "device-provisioning-result.json", {
        "checkedAtUtc": datetime.now(timezone.utc).isoformat(),
        "thingName": "thing", "additionalCertificateCreated": True,
        "previousCertificatesRevoked": False, "secretsCreatedWithoutOverwrite": True,
        "firmwareUploaded": False,
    })
    print("Credenciales privadas creadas y vinculadas al Thing; no se cargó firmware.")


if __name__ == "__main__":
    main()
