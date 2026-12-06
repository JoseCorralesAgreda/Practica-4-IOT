"""Exportaciones sintéticas: no constituyen evidencia del prototipo."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from test_storage import NOW, valid_event

from backend.storage_function import validate_record
from reports.exporter import atomic_json, load_rows, snapshot, validate_window
from reports.repository import Limits, query_window
from scripts.analyze_measurements import summarize_measurements
from scripts.estimate_usage import report_usage


class ReportsTests(unittest.TestCase):
    def setUp(self):
        self.row = validate_record(valid_event(), NOW)
        self.things = ["ambientador-dos"]

    def export(self, rows, now=NOW):
        return snapshot(rows, self.things, NOW - 60000, NOW, now, "synthetic", {"complete": True})

    def test_whitelist_deduplicates_without_leaking_extra_fields(self):
        self.row.update(activationId="private", userId="private", extra="private")
        result = self.export([self.row, self.row])
        self.assertEqual(len(result["records"]), 1)
        self.assertEqual(result["quality"]["duplicates"], 1)
        self.assertNotIn("private", json.dumps(result))

    def test_bad_record_makes_export_incomplete(self):
        self.row["lowLevel"] = 1
        result = self.export([self.row])
        self.assertFalse(result["complete"])
        self.assertEqual(result["quality"]["invalid"], 1)

    def test_ttl_and_other_thing_are_excluded(self):
        self.assertEqual(self.export([self.row], NOW + 8 * 86400000)["records"], [])
        other = copy.deepcopy(self.row)
        other["thingName"] = "other"
        self.assertEqual(self.export([other])["quality"]["outside"], 1)

    def test_unknown_clock_is_preserved_separately_from_dated_window(self):
        event = valid_event()
        event["reported"].update(observedAtMs=0, sampledAt=0)
        row = validate_record(event, NOW)
        self.assertFalse(self.export([row])["records"][0]["clockKnown"])

    def test_invalid_window_rejected_before_query(self):
        for things, start, end in (
            ([], NOW, NOW),
            (["x"], NOW, NOW - 1),
            (["x"], NOW - 8 * 86400000, NOW),
        ):
            with self.assertRaises(ValueError):
                validate_window(things, start, end)

    def test_empty_page_with_cursor_still_paginates_and_queries_unknown_clock(self):
        table = Mock()
        cursor = {"thingName": self.things[0], "recordKey": "cursor"}
        table.query.side_effect = [
            {"Items": [], "LastEvaluatedKey": cursor},
            {"Items": [self.row]},
            {"Items": []},
        ]
        rows, info = query_window(table, self.things, NOW - 60000, NOW, sleep=lambda _: None)
        self.assertEqual(rows, [self.row])
        self.assertTrue(info["complete"])
        self.assertEqual(table.query.call_args_list[1].kwargs["ExclusiveStartKey"], cursor)
        self.assertEqual(table.query.call_count, 3)
        table.scan.assert_not_called()

    def test_budget_is_global_and_returns_incomplete(self):
        table = Mock()
        table.query.return_value = {"Items": [self.row], "LastEvaluatedKey": {"k": "next"}}
        _, info = query_window(
            table, self.things, NOW - 60000, NOW, Limits(pages=1), sleep=lambda _: None
        )
        self.assertFalse(info["complete"])
        self.assertEqual(table.query.call_count, 1)

    def test_local_pagination_cursor_cannot_be_silently_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rows.json"
            path.write_text(json.dumps({"Items": [], "LastEvaluatedKey": {"a": "b"}}))
            with self.assertRaises(ValueError):
                load_rows(path)

    def test_atomic_file_replacement_preserves_previous_on_serialization_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            atomic_json(path, {"old": 1})
            with self.assertRaises(ValueError):
                atomic_json(path, {"invalid": float("nan")})
            self.assertEqual(json.loads(path.read_text()), {"old": 1})
            self.assertEqual(len(list(Path(directory).iterdir())), 1)

    def test_minimum_ten_measurements_and_maximum_not_only_mean(self):
        rows = [
            {
                "metric": "voice_to_servo",
                "condition": "normal",
                "run": str(i),
                "durationMs": "1000",
                "physical": "true",
                "evidence": "video",
            }
            for i in range(10)
        ]
        self.assertEqual(summarize_measurements(rows[:9])["groups"][0]["status"], "No verificado")
        rows[-1]["durationMs"] = "6000"
        result = summarize_measurements(rows)["groups"][0]
        self.assertEqual(result["status"], "No cumple")
        self.assertEqual(result["maximumMs"], 6000)
        self.assertEqual(result["meanMs"], 1500)
        with self.assertRaises(ValueError):
            summarize_measurements(rows + [rows[0]])

    def test_usage_estimate_is_not_claim_of_free_tier(self):
        result = report_usage()
        self.assertGreater(result["eventualReadUnits"], 0)
        with self.assertRaises(ValueError):
            report_usage(refresh_seconds=0)


if __name__ == "__main__":
    unittest.main()
