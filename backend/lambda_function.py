"""Backend de una skill personalizada. Handler: lambda_function.lambda_handler."""

import hashlib
import json
import logging
import os
import re
import time
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import BotoCoreError, ClientError

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)


class AmbientadorSkill:
    """Resuelve al usuario en DynamoDB y controla exclusivamente el Shadow clásico."""

    def __init__(self, table, iot, shadow, skill_id, allow_legacy_binding=False):
        self.table = table
        self.iot = iot
        self.shadow = shadow
        self.skill_id = skill_id
        self.allow_legacy_binding = allow_legacy_binding

    def bind_code(self, user_id, value):
        """El código identifica un permiso temporal, ligado a un usuario concreto."""
        if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{7}", value):
            return self.respond("Indica el código de ocho dígitos entregado por el administrador.")
        key = "pair#" + hashlib.sha256(value.encode("ascii")).hexdigest()
        grant = self.table.get_item(Key={"userId": key}, ConsistentRead=True).get("Item", {})
        expires = grant.get("expiresAt", 0)
        # DynamoDB devuelve Decimal: admitir un entero representable, nunca texto/bool.
        valid_expiry = (
            type(expires) in (int, Decimal)
            and (not isinstance(expires, Decimal) or expires.is_finite())
            and expires == int(expires)
            and int(expires) > int(time.time())
        )
        thing = grant.get("thingName", "")
        if (
            grant.get("authorizedUserId") != user_id
            or not valid_expiry
            or not isinstance(thing, str)
            or not re.fullmatch(r"(?:thing|ambientador-[A-Za-z0-9_-]{1,116})", thing)
        ):
            return self.respond("El código no está autorizado para tu cuenta o ya venció.")
        try:
            self.iot.describe_thing(thingName=thing)
        except ClientError as error:
            if error.response["Error"]["Code"] == "ResourceNotFoundException":
                return self.respond("El objeto autorizado ya no existe; consulta al administrador.")
            raise
        self.table.put_item(
            Item={
                "userId": user_id,
                "thingName": thing,
                "fechaVinculacion": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
        )
        return self.respond("Vinculé tu ambientador a tu cuenta. Reemplaza el vínculo anterior.")

    @staticmethod
    def respond(text, end=False):
        response = {
            "outputSpeech": {"type": "PlainText", "text": text},
            "shouldEndSession": end,
        }
        if not end:
            response["reprompt"] = {
                "outputSpeech": {"type": "PlainText", "text": "Puedes pedir ayuda o decir salir."}
            }
        return {"version": "1.0", "response": response}

    def get_shadow(self, thing):
        try:
            result = self.shadow.get_thing_shadow(thingName=thing)
            return json.loads(result["payload"].read())
        except ClientError as error:
            if error.response["Error"]["Code"] == "ResourceNotFoundException":
                return {"state": {}}
            raise

    def command(self, thing, request_id=None, automatic=None, cooldown_seconds=None):
        # Versionado evita sobrescribir otro comando concurrente. Un Shadow es
        # estado persistente, no una cola: se admite una activación pendiente.
        for _ in range(3):
            document = self.get_shadow(thing)
            state = document.get("state", {})
            desired = state.get("desired", {})
            reported = state.get("reported", {})
            if request_id:
                if desired.get("activationId") == request_id:
                    return self.respond("Esta solicitud ya fue enviada al ambientador.")
                pending = desired.get("activationId")
                if pending and pending != reported.get("activationId"):
                    return self.respond(
                        "Ya hay una activación pendiente. Espera a que el dispositivo la procese."
                    )
                actuator_state = reported.get("motorState", reported.get("servoState"))
                if actuator_state in ("powered", "recovering", "pressing", "returning"):
                    return self.respond(
                        "El ambientador está realizando un ciclo. Espera un momento."
                    )
                changes = {"activationId": request_id}
            elif cooldown_seconds is not None:
                changes = {"cooldownSeconds": cooldown_seconds}
            else:
                changes = {"automatic": automatic}
            payload = {"state": {"desired": changes}}
            if "version" in document:
                payload["version"] = document["version"]
            try:
                self.shadow.update_thing_shadow(
                    thingName=thing, payload=json.dumps(payload).encode()
                )
                text = "Envié la activación al ambientador."
                if automatic is not None:
                    text = (
                        "Solicité activar el modo automático."
                        if automatic
                        else "Solicité desactivar el modo automático."
                    )
                if cooldown_seconds is not None:
                    text = f"Solicité un intervalo automático de {cooldown_seconds} segundos."
                return self.respond(text + " Si está desconectado, la aplicará al reconectarse.")
            except ClientError as error:
                if error.response["Error"]["Code"] != "ConflictException":
                    raise
        return self.respond("El estado está cambiando. Inténtalo nuevamente en unos segundos.")

    def handle(self, event):
        system = event.get("context", {}).get("System", {})
        if not self.skill_id or system.get("application", {}).get("applicationId") != self.skill_id:
            raise ValueError("Skill no autorizada")
        user_id = system.get("user", {}).get("userId")
        if not user_id:
            raise ValueError("Falta context.System.user.userId")
        request = event.get("request", {})
        if request.get("type") == "SessionEndedRequest":
            return {"version": "1.0", "response": {}}
        # Lectura consistente en cada solicitud, sin depender de la sesión Alexa.
        binding = self.table.get_item(Key={"userId": user_id}, ConsistentRead=True).get("Item")
        if request.get("type") == "LaunchRequest":
            if not binding:
                return self.respond(
                    "Bienvenido. Di: vincula con el código, seguido de ocho dígitos."
                )
            return self.respond(
                "Puedes activar el ambientador, consultar presencia o cambiar el modo automático."
            )
        if request.get("type") != "IntentRequest":
            return self.respond("No pude interpretar esa solicitud. Puedes pedir ayuda.")
        intent = request.get("intent", {})
        name = intent.get("name", "")
        if name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
            return self.respond("Hasta luego.", end=True)
        if name in ("AMAZON.HelpIntent", "AMAZON.FallbackIntent"):
            return self.respond(
                "Di vincula con el código de ocho dígitos; activa el ambientador; hay movimiento; "
                "cuál es el nivel de fragancia; de qué color está el led; "
                "cuál es el estado del motor; activa o desactiva el modo automático; "
                "cambia el intervalo a trescientos segundos; cuál es el intervalo; "
                "o desvincula mi ambientador."
            )
        if name == "VincularCodigoIntent":
            return self.bind_code(user_id, intent.get("slots", {}).get("codigo", {}).get("value"))
        if name == "VincularIntent":
            if not self.allow_legacy_binding:
                return self.respond("Para vincular, di vincula con el código de ocho dígitos.")
            slot = intent.get("slots", {}).get("thingName", {})
            thing = slot.get("value", "").strip()
            for authority in slot.get("resolutions", {}).get("resolutionsPerAuthority", []):
                if authority.get("status", {}).get("code") == "ER_SUCCESS_MATCH":
                    thing = authority["values"][0]["value"]["name"]
                    break
            if not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}", thing):
                return self.respond(
                    "Indica un nombre válido. Por ejemplo: vincula mi ambientador con thing."
                )
            try:
                self.iot.describe_thing(thingName=thing)
            except ClientError as error:
                if error.response["Error"]["Code"] == "ResourceNotFoundException":
                    return self.respond(
                        "Ese objeto no existe. Revisa su nombre e intenta vincularlo otra vez."
                    )
                raise
            self.table.put_item(
                Item={
                    "userId": user_id,
                    "thingName": thing,
                    "fechaVinculacion": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                }
            )
            return self.respond(
                "Vinculé tu ambientador. Esta vinculación reemplaza cualquier vinculación anterior."
            )
        if name == "DesvincularIntent":
            self.table.delete_item(Key={"userId": user_id})
            return self.respond(
                "Eliminé tu vinculación. El modo automático del dispositivo no cambia."
            )
        if not binding:
            return self.respond(
                "No tienes un objeto vinculado. Di: vincula con el código de ocho dígitos."
            )
        thing = binding["thingName"]
        if name == "ActivarIntent":
            request_id = request.get("requestId", "")
            if not isinstance(request_id, str) or not 1 <= len(request_id) <= 128:
                return self.respond(
                    "La solicitud no tiene un identificador válido. Inténtalo otra vez."
                )
            return self.command(thing, request_id=request_id)
        if name in ("ActivarAutomaticoIntent", "DesactivarAutomaticoIntent"):
            return self.command(thing, automatic=name == "ActivarAutomaticoIntent")
        if name == "CambiarIntervaloIntent":
            value = intent.get("slots", {}).get("segundos", {}).get("value", "")
            if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,5}", value):
                return self.respond(
                    "Indica un número entero entre cinco y ochenta y seis mil cuatrocientos segundos."
                )
            seconds = int(value)
            if not 5 <= seconds <= 86400:
                return self.respond(
                    "El intervalo debe estar entre cinco y ochenta y seis mil cuatrocientos segundos."
                )
            return self.command(thing, cooldown_seconds=seconds)
        if name not in (
            "ConsultarSensorIntent",
            "ConsultarMotorIntent",
            "ConsultarAutomaticoIntent",
            "ConsultarNivelIntent",
            "ConsultarLedIntent",
            "ConsultarIntervaloIntent",
        ):
            return self.respond("No reconozco ese comando. Puedes pedir ayuda.")
        document = self.get_shadow(thing)
        reported = document.get("state", {}).get("reported", {})
        timestamp = reported.get("sampledAt", 0)
        if (
            type(timestamp) is not int
            or time.time() - timestamp > 180
            or timestamp > time.time() + 10
        ):
            return self.respond("No tengo datos recientes del dispositivo. Comprueba su conexión.")
        if name in ("ConsultarNivelIntent", "ConsultarLedIntent"):
            if reported.get("levelReady") is not True or type(reported.get("lowLevel")) is not bool:
                return self.respond("Todavía no tengo una lectura válida del nivel.")
            if name == "ConsultarNivelIntent":
                text = (
                    "El nivel de fragancia es bajo."
                    if reported["lowLevel"]
                    else "Hay fragancia a la altura del sensor."
                )
                return self.respond(
                    text
                    + " Es una detección puntual, no un porcentaje. El aviso no bloquea las dosis."
                )
            colors = {"green": "verde", "red": "rojo"}
            color = colors.get(reported.get("ledColor"))
            if color is None:
                return self.respond("Todavía no tengo un color confirmado del led.")
            return self.respond(f"El led está {color}. Su color indica el nivel de fragancia.")
        if name == "ConsultarIntervaloIntent":
            value = reported.get("cooldownSeconds")
            if type(value) is not int or not 5 <= value <= 86400:
                return self.respond("Todavía no tengo un intervalo confirmado.")
            return self.respond(
                f"El intervalo mínimo entre inicios de dosis automáticas es {value} segundos. "
                "Las dosis por voz pueden ejecutarse fuera de ese intervalo, si el motor está libre."
            )
        if name == "ConsultarSensorIntent":
            if not reported.get("pirReady", False):
                return self.respond(
                    "El sensor está estabilizándose. Espera un minuto desde el encendido."
                )
            if not isinstance(reported.get("presence"), bool):
                return self.respond("Todavía no tengo una lectura válida del sensor.")
            text = (
                "La última lectura detectó movimiento."
                if reported["presence"]
                else "La última lectura no detectó movimiento."
            )
            return self.respond(text + " El PIR no confirma la presencia de una persona inmóvil.")
        if name == "ConsultarAutomaticoIntent":
            if not isinstance(reported.get("automatic"), bool):
                return self.respond("Todavía no tengo un estado confirmado del modo automático.")
            return self.respond(
                "El modo automático reportado está "
                + ("activado." if reported["automatic"] else "desactivado.")
            )
        states = {
            "idle": "en reposo",
            "pressing": "en la fase de activación",
            "returning": "en fase de retorno del servo heredado",
            "powered": "con la salida habilitada",
            "recovering": "deshabilitado, esperando la recuperación mecánica",
        }
        state = states.get(reported.get("motorState", reported.get("servoState")))
        if state is None:
            return self.respond("Todavía no tengo un estado válido del motor.")
        return self.respond(
            f"El controlador reporta el motor {state}. No se mide movimiento, corriente ni cantidad atomizada."
        )


_skill = None


def lambda_handler(event, context):
    """Boto3 usa el rol de ejecución de Lambda; no hay access keys en el código."""
    global _skill
    try:
        if _skill is None:
            region = os.environ["IOT_REGION"]
            _skill = AmbientadorSkill(
                boto3.resource("dynamodb").Table(os.environ["BINDINGS_TABLE"]),
                boto3.client("iot", region_name=region),
                boto3.client(
                    "iot-data", region_name=region, endpoint_url=os.environ["IOT_DATA_ENDPOINT"]
                ),
                os.environ["ALEXA_SKILL_ID"],
                allow_legacy_binding=os.environ.get("ALLOW_LEGACY_BINDING", "false") == "true",
            )
        return _skill.handle(event)
    except (ClientError, BotoCoreError):
        # No registrar eventos completos, userId, certificados ni credenciales.
        LOGGER.exception("Fallo al acceder a un servicio AWS")
        return AmbientadorSkill.respond(
            "No pude acceder al servicio. Inténtalo de nuevo en unos segundos."
        )
