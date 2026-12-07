"""Ejecuta el flujo local completo sin escribir en el dashboard del usuario."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_storage import NOW, valid_event

from backend.storage_function import validate_record
from scripts import export_reports


class ExportCliTests(unittest.TestCase):
    def test_local_source_becomes_sanitized_snapshot_and_status(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.json"
            row = validate_record(valid_event(), NOW)
            row["activationId"] = "do-not-export"
            source.write_text(json.dumps([row]), encoding="utf-8")
            argv = [
                "export_reports",
                "--input",
                str(source),
                "--thing",
                "ambientador-dos",
                "--provenance",
                "synthetic",
            ]
            with (
                patch.object(export_reports, "ROOT", root),
                patch("sys.argv", argv),
                patch.object(export_reports.time, "time", return_value=NOW / 1000),
            ):
                export_reports.main()
            snapshot = json.loads((root / "reports/web/data/snapshot.json").read_text())
            self.assertEqual(len(snapshot["records"]), 1)
            self.assertEqual(snapshot["provenance"], "synthetic")
            self.assertNotIn("do-not-export", json.dumps(snapshot))
            status = json.loads((root / "reports/web/data/status.json").read_text())
            self.assertTrue(status["ok"])

    def test_invalid_source_preserves_previous_snapshot_and_marks_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "reports/web/data"
            destination.mkdir(parents=True)
            (destination / "snapshot.json").write_text('{"previous":true}')
            source = root / "source.json"
            source.write_text('[{"bad":"row"}]')
            argv = ["export_reports", "--input", str(source), "--thing", "thing"]
            with patch.object(export_reports, "ROOT", root), patch("sys.argv", argv):
                with self.assertRaises(SystemExit) as error:
                    export_reports.main()
                self.assertEqual(error.exception.code, 1)
            self.assertEqual(
                json.loads((destination / "snapshot.json").read_text()), {"previous": True}
            )
            self.assertFalse(json.loads((destination / "status.json").read_text())["ok"])

    def test_aws_requires_operator_verification_before_reading_config(self):
        argv = ["export_reports", "--config", "does-not-exist.json"]
        with patch("sys.argv", argv), patch("sys.stderr"), self.assertRaises(SystemExit) as error:
            export_reports.main()
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
