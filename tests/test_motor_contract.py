"""Motor DC: datos sintéticos, compatibilidad histórica y órdenes Alexa."""

import copy
import json
import unittest
from unittest.mock import Mock

import test_backend
from test_storage import NOW, valid_event

from backend.storage_function import store_record, validate_record
from reports.exporter import snapshot
from scripts.analyze_evidence import summarize


def motor_event(state="recovering", source="powered"):
    event = valid_event()
    reported = event["reported"]
    reported.pop("servoState")
    reported.pop("servoAngle")
    reported.update(
        schemaVersion=5,
        motorState=state,
        motorEnabled=state == "powered",
        motorPulseMs=500,
        motorRecoveryMs=3000,
        recordKind="event",
        event={"actuator": "motor", "from": source, "to": state, "origin": "voz"},
    )
    return event


class MotorContractTests(unittest.TestCase):
    def test_all_transitions_and_low_level_are_stored(self):
        for source, target in (
            ("idle", "powered"), ("powered", "recovering"), ("recovering", "idle")
        ):
            with self.subTest(target=target):
                item = validate_record(motor_event(target, source), NOW)
                self.assertTrue(item["lowLevel"])
                self.assertEqual(item["event"]["to"], target)
                self.assertNotIn("servoAngle", item)

    def test_invalid_motor_records_never_write(self):
        for field, value in (
            ("schemaVersion", 6), ("motorEnabled", 0), ("motorEnabled", True),
            ("motorState", "returning"), ("motorState", []),
            ("motorPulseMs", True), ("motorPulseMs", 0), ("motorPulseMs", 10001),
            ("motorRecoveryMs", 2999), ("motorRecoveryMs", 60001),
            ("servoAngle", 0), ("servoState", "idle"),
            ("event", {"actuator": "motor", "from": "powered", "to": "idle", "origin": "voz"}),
            ("event", {"actuator": "servo", "from": "returning", "to": "idle", "origin": "voz"}),
        ):
            with self.subTest(field=field, value=value):
                event = motor_event()
                event["reported"][field] = value
                table = Mock()
                self.assertEqual(store_record(event, table, NOW)["status"], "discarded")
                table.put_item.assert_not_called()

    def test_shadow_null_cleanup_and_reading(self):
        event = motor_event()
        event["reported"].update(
            servoState=None, servoAngle=None, recordKind="reading", event=None
        )
        item = validate_record(event, NOW)
        self.assertNotIn("event", item)
        self.assertNotIn("servoState", item)

    def test_rgb_still_allowed_in_v5(self):
        event = motor_event()
        event["reported"]["event"] = {
            "actuator": "rgb", "from": "green", "to": "red", "origin": "edge"
        }
        self.assertEqual(validate_record(event, NOW)["event"]["actuator"], "rgb")

    def test_mixed_history_exports_and_counts_motor_once(self):
        old = validate_record(valid_event(), NOW)
        rows = [old]
        for n, (source, target) in enumerate(
            (("recovering", "idle"), ("idle", "powered"),
             ("powered", "recovering"), ("recovering", "idle")), start=2
        ):
            event = motor_event(target, source)
            event["reported"]["messageId"] = "p4-" + "a" * 24 + f"-{n}"
            rows.append(validate_record(event, NOW))
        result = snapshot(
            rows, [old["thingName"]], NOW - 60000, NOW, NOW,
            "synthetic", {"complete": True}
        )
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["records"]), 5)
        self.assertEqual(summarize(rows)["completedCyclesByOrigin"], {"voz": 1})
        self.assertNotIn("activationId", json.dumps(result))

    def test_v4_cannot_claim_motor_event(self):
        event = valid_event()
        event["reported"].update(recordKind="event", event=motor_event()["reported"]["event"])
        self.assertEqual(store_record(event, Mock(), NOW)["status"], "discarded")


class MotorAlexaTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_backend.SkillTests()
        self.fixture.setUp()

    def test_busy_motor_states_prevent_new_desired(self):
        f = self.fixture
        for state in ("powered", "recovering"):
            f.document["state"]["reported"]["motorState"] = state
            self.assertIn("realizando un ciclo", f.speech(f.event("ActivarIntent")))
        f.shadow.update_thing_shadow.assert_not_called()

    def test_idle_motor_takes_precedence_over_legacy_shadow(self):
        f = self.fixture
        f.document["state"]["reported"].update(motorState="idle", servoState="pressing")
        self.assertIn("Envié", f.speech(f.event("ActivarIntent")))
        payload = json.loads(f.shadow.update_thing_shadow.call_args.kwargs["payload"])
        self.assertEqual(list(payload["state"]), ["desired"])

    def test_motor_consultation_does_not_claim_physical_feedback(self):
        f = self.fixture
        original = copy.deepcopy(f.document)
        for state in ("idle", "powered", "recovering"):
            f.document["state"]["reported"]["motorState"] = state
            text = f.speech(f.event("ConsultarMotorIntent"))
            self.assertIn("No se mide", text)
        f.shadow.update_thing_shadow.assert_not_called()
        self.assertEqual(f.document["state"]["desired"], original["state"]["desired"])
