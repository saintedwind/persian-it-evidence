import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReferenceReportTests(unittest.TestCase):
    def test_both_report_sections_identify_their_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "reference.json"
            subprocess.run(
                [sys.executable, str(ROOT / "evaluate_reference.py"), "--output", str(output)],
                check=True,
                capture_output=True,
            )
            report = json.loads(output.read_bytes())

        for section, filename, digest_key in [
            ("expansion", "reference-expansion-cases.json", "cases_sha256"),
            ("legacy", "reference-cases.json", "legacy_cases_sha256"),
        ]:
            with self.subTest(section=section):
                raw = (ROOT / "data" / filename).read_bytes()
                self.assertEqual(report[digest_key], hashlib.sha256(raw).hexdigest())
                self.assertEqual(report[section]["total"], len(json.loads(raw)["cases"]))
