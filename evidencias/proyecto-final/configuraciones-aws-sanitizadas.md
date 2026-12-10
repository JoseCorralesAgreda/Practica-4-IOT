# Configuraciones AWS sanitizadas recuperadas (estado desplegado v4: 6–7 de diciembre de 2026)

Este registro consolida las políticas IAM, política de AWS IoT y resultados de verificación recuperados de los archivos locales de despliegue (`.local/deployment/`), omitiendo identificadores sensibles de cuenta, tokens de skill, certificados y claves privadas.

> **Alcance temporal:** estas configuraciones reflejan el estado remoto revalidado el **7 de diciembre de 2026** (8 dic UTC) sobre la versión **v4** (servomotor). La migración de infraestructura hacia el contrato **v5** (motor DC) está preparada en [infra/history-rule.sql](../../infra/history-rule.sql), [backend/storage_function.py](../../backend/storage_function.py) e [infra/practica4-stack.template.json](../../infra/practica4-stack.template.json), pendiente de despliegue tras renovar la sesión AWS y verificar elegibilidad de capa gratuita.

## 1. Política de AWS IoT del dispositivo (`AmbientadorThingPolicy`)

Recuperada de `.local/deployment/iot-policy.json` (limitada al cliente y tópicos Shadow del Thing `thing`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:us-east-2:<CUENTA_AWS>:client/thing"
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": [
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/get",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/update"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "iot:Subscribe",
      "Resource": [
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topicfilter/$aws/things/thing/shadow/get/accepted",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topicfilter/$aws/things/thing/shadow/get/rejected",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topicfilter/$aws/things/thing/shadow/update/delta",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topicfilter/$aws/things/thing/shadow/update/accepted",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topicfilter/$aws/things/thing/shadow/update/rejected"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "iot:Receive",
      "Resource": [
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/get/accepted",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/get/rejected",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/update/delta",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/update/accepted",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:topic/$aws/things/thing/shadow/update/rejected"
      ]
    }
  ]
}
```

## 2. Política del rol IAM de Lambda Alexa

Recuperada de `.local/deployment/alexa-role-policy.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iot:DescribeThing",
        "iot:GetThingShadow",
        "iot:UpdateThingShadow"
      ],
      "Resource": [
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:thing/thing",
        "arn:aws:iot:us-east-2:<CUENTA_AWS>:thing/ambientador-dos"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:DeleteItem"
      ],
      "Resource": "arn:aws:dynamodb:us-east-2:<CUENTA_AWS>:table/AmbientadorVinculaciones"
    },
    {
      "Effect": "Allow",
      "Action": "logs:CreateLogGroup",
      "Resource": "arn:aws:logs:us-east-2:<CUENTA_AWS>:*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:us-east-2:<CUENTA_AWS>:log-group:/aws/lambda/Alexa:*"
    }
  ]
}
```

**Análisis de mínimo privilegio:** el acceso IoT está restringido únicamente a dos Things concretos (`thing` y `ambientador-dos`), y el acceso DynamoDB se limita a `GetItem`, `PutItem` y `DeleteItem` sobre `AmbientadorVinculaciones`, sin acceso a la tabla de histórico ni a `Scan`. El permiso `logs:CreateLogGroup` conserva comodín de grupo porque el grupo ya existía desde el despliegue inicial; en endurecimiento productivo puede retirarse al estar creado `/aws/lambda/Alexa`.

## 3. Política de invocación de la skill sobre Lambda Alexa

Recuperada de `.local/deployment/alexa-invoke-policy.json` (restringida por `EventSourceToken` al identificador de la skill):

```json
{
  "Version": "2012-10-17",
  "Id": "default",
  "Statement": [
    {
      "Sid": "AlexaSkillInvoke",
      "Effect": "Allow",
      "Principal": { "Service": "alexa-appkit.amazon.com" },
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:us-east-2:<CUENTA_AWS>:function:Alexa",
      "Condition": {
        "StringEquals": {
          "lambda:EventSourceToken": "amzn1.ask.skill.<SKILL_ID_AUTORIZADO>"
        }
      }
    }
  ]
}
```

## 4. Política IAM de solo lectura para el exportador de reportes (`reports-read-policy`)

Recuperada de `.local/deployment/reports-read-policy.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "dynamodb:Query",
      "Resource": "arn:aws:dynamodb:us-east-2:<CUENTA_AWS>:table/ambientador-p4-HistoryTable-YBDZ42IAGZOK",
      "Condition": {
        "ForAllValues:StringEquals": {
          "dynamodb:LeadingKeys": ["thing"]
        }
      }
    }
  ]
}
```

**Análisis de mínimo privilegio:** concede exclusivamente `dynamodb:Query` sobre la tabla histórica y restringe la clave de partición (`dynamodb:LeadingKeys`) al Thing `thing`, sin `Scan`, escrituras ni acceso al Shadow o a `AmbientadorVinculaciones`.

## 5. Resultados de verificación remota y prueba sintética (7 de diciembre de 2026 / 8 dic UTC)

Recuperados de `.local/deployment/verification-result.json` y `smoke-result.json` (ejecución sobre v4, antes de la migración a motor DC):

- `checkedAtUtc` (verificación): `2026-12-08T01:12:27.563709+00:00`
- `stackStatus`: `UPDATE_COMPLETE` (`ambientador-p4`)
- `ruleEnabled`: `true`, `ruleSqlMatches`: `true`, `storageSourceMatches`: `true`
- `historyTtl`: `ENABLED` sobre atributo `expiresAt`
- `secretsFilePresent`: `true`, `thingMatches`: `true`, `endpointMatches`: `true`, `activeAttachedCertificateMatches`: `true`, `physicalDeviceTested`: `false`
- Prueba sintética (`2026-12-08T01:12:45.027617+00:00`): `synthetic: true`, `physicalDeviceUsed: false`, `stored: true`, `readAttempts: 3`, `visibilityUpperBoundMs: 4394`, `duplicate: "duplicate"`, `alexaLaunchGuidesPairingByCode: true`, `syntheticDataRemoved: true`.
