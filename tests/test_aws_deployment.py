"""La condición gratuita debe fallar antes de cualquier actualización remota."""

import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

from scripts.deploy_existing_aws import verify_free_plan


class FreePlanTests(unittest.TestCase):
    def setUp(self):
        self.session = Mock()
        self.client = self.session.client.return_value
        self.plan = {
            "accountId": "123456789012", "accountPlanType": "FREE",
            "accountPlanStatus": "ACTIVE",
            "accountPlanExpirationDate": datetime.now(timezone.utc) + timedelta(days=1),
            "accountPlanRemainingCredits": {"amount": 10},
        }
        self.client.get_account_plan_state.return_value = self.plan
        self.client.get_paginator.return_value.paginate.return_value = [
            {"freeTierUsages": []}
        ]

    def test_empty_usage_remains_empty_not_an_invented_zero(self):
        result = verify_free_plan(self.session, "123456789012")
        self.assertEqual(result["usage"], [])

    def test_rejects_paid_inactive_expired_empty_credit_and_other_account(self):
        for field, value in (
            ("accountPlanType", "PAID"), ("accountPlanStatus", "EXPIRED"),
            ("accountPlanExpirationDate", datetime.now(timezone.utc) - timedelta(days=1)),
            ("accountPlanRemainingCredits", {"amount": 0}), ("accountId", "999999999999"),
        ):
            with self.subTest(field=field):
                self.client.get_account_plan_state.return_value = {**self.plan, field: value}
                with self.assertRaises(ValueError):
                    verify_free_plan(self.session, "123456789012")

    def test_checks_usage_on_later_pages_and_forecast(self):
        self.client.get_paginator.return_value.paginate.return_value = [
            {"freeTierUsages": []},
            {"freeTierUsages": [{"limit": 10, "actualUsageAmount": 1,
                                 "forecastedUsageAmount": 10}]},
        ]
        with self.assertRaises(ValueError):
            verify_free_plan(self.session, "123456789012")
