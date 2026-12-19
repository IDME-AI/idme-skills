"""Exercise the documented CLI without writing into the skill."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2] / "skills/field/field-stress-prediction"


class StressProfile(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "result.csv"

    def cli(self, source):
        return subprocess.run([sys.executable, "-B", "scripts/profile.py", source,
                               "--output", self.out], cwd=ROOT, capture_output=True,
                              encoding="utf-8", timeout=15)

    def test_bounds_and_holdout(self):
        run = self.cli("examples/profile.csv")
        self.assertEqual(run.returncode, 0, run.stderr)
        with self.out.open(encoding="utf-8-sig", newline="") as f:
            rows = {r["id"]: r for r in csv.DictReader(f)}
        self.assertEqual(set(rows), {"V1", "T1", "T2", "T3"})
        self.assertEqual(float(rows["V1"]["residual_mpa"]), 0.5)
        self.assertEqual(float(rows["T1"]["estimate_mpa"]), 17)
        self.assertEqual(rows["T2"]["status"], "outside_range")
        self.assertEqual(rows["T3"]["status"], "insufficient_controls")
        for point in ("T2", "T3"):
            self.assertEqual(rows[point]["estimate_mpa"], "")
        first = self.out.read_bytes()
        self.assertNotEqual(self.cli("examples/profile.csv").returncode, 0)
        self.assertEqual(first, self.out.read_bytes())

    def test_reject_invalid_input(self):
        source = self.out.with_name("bad.csv")
        for bad in ("P3,A,50,fit,10", "P3,A,45,fit,nan", "P3,A,10,target,8"):
            with self.subTest(bad=bad):
                data = (ROOT / "examples/profile.csv").read_text(encoding="utf-8")
                source.write_text(data + bad + "\n", encoding="utf-8")
                self.assertNotEqual(self.cli(source).returncode, 0)
                self.assertFalse(self.out.exists())
