"""Permisos de vinculación por usuario, sin AWS ni códigos reales."""

import hashlib
import time
import unittest
from decimal import Decimal
from unittest.mock import Mock

from backend.lambda_function import AmbientadorSkill
from scripts.prepare_pairing import prepare


class PairingTests(unittest.TestCase):
    def setUp(self):
        self.table, self.iot, self.shadow = Mock(), Mock(), Mock()
        self.skill = AmbientadorSkill(self.table, self.iot, self.shadow, "test")
        self.grant = {
            "authorizedUserId": "user-a",
            "thingName": "ambientador-nuevo",
            "expiresAt": Decimal(int(time.time()) + 600),
        }
        self.table.get_item.return_value = {"Item": self.grant}

    def test_code_binds_authorized_user_to_new_thing(self):
        self.skill.bind_code("user-a", "12345678")
        self.table.get_item.assert_called_once_with(
            Key={"userId": "pair#" + hashlib.sha256(b"12345678").hexdigest()}, ConsistentRead=True
        )
        item = self.table.put_item.call_args.kwargs["Item"]
        self.assertEqual(item["thingName"], "ambientador-nuevo")
        self.assertEqual(item["userId"], "user-a")
        self.shadow.update_thing_shadow.assert_not_called()

    def test_another_user_cannot_claim_code(self):
        self.skill.bind_code("user-b", "12345678")
        self.table.put_item.assert_not_called()
        self.iot.describe_thing.assert_not_called()

    def test_invalid_expired_or_out_of_scope_grant_never_writes(self):
        for field, value in (
            ("expiresAt", 0),
            ("expiresAt", "9999999999"),
            ("expiresAt", True),
            ("expiresAt", Decimal("NaN")),
            ("thingName", "foreign-device"),
        ):
            original = self.grant[field]
            self.grant[field] = value
            self.skill.bind_code("user-a", "12345678")
            self.grant[field] = original
        self.table.put_item.assert_not_called()

    def test_bad_code_never_reads_registry(self):
        for code in (None, "01234567", "1234", "12 345 678", 12345678):
            self.skill.bind_code("user-a", code)
        self.table.get_item.assert_not_called()

    def test_legacy_link_is_disabled_by_default(self):
        event = {
            "context": {
                "System": {"application": {"applicationId": "test"}, "user": {"userId": "user-a"}}
            },
            "request": {"type": "IntentRequest", "intent": {"name": "VincularIntent"}},
        }
        self.skill.handle(event)
        self.table.put_item.assert_not_called()

    def test_local_preparation_has_bounded_expiry_and_hashed_code(self):
        code, grant = prepare(
            {"authorizedUserId": "amzn1.ask.account.ficticio", "thingName": "ambientador-nuevo"},
            100,
        )
        self.assertEqual(len(code), 8)
        self.assertEqual(grant["expiresAt"], 3700)
        self.assertNotIn(code, grant["userId"])


if __name__ == "__main__":
    unittest.main()
