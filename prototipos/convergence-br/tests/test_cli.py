import csv
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_custom_run_from_another_directory_does_not_change_reference_results(self):
        with TemporaryDirectory() as d:
            run = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(ROOT / "scripts" / "run.py"),
                    "--suite",
                    "custom",
                    "--rule",
                    "curves",
                    "--scenario",
                    "steady",
                    "--horizon",
                    "1080",
                    "--replan",
                    "180",
                    "--out",
                    "measurements",
                ],
                text=True,
                cwd=d,
                capture_output=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            dest = Path(d) / "measurements"
            with (dest / "economies.csv").open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1)
            self.assertEqual((rows[0]["rule"], rows[0]["status"]), ("curves", "settled"))
            self.assertTrue((dest / "periods.csv").exists())
