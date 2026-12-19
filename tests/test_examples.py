"""Run the packaged CLI examples with isolated outputs."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as data:
        return list(csv.DictReader(data))


class Examples(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def cli(self, skill, script, *args):
        folder = SKILLS / skill.split("-")[0] / skill
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", f"scripts/{script}.py", *args],
            cwd=folder, capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_triaxial(self):
        path = self.out / "plan.csv"
        skill = "research-true-triaxial-design"
        self.cli(skill, "matrix", "--s3", "10", "--s2", "10", "30", "50",
                 "--lengths", "100", "50", "50", "--blocks", "3", "--seed", "42",
                 "--f2-limit", "200", "--out", path)
        rows = read_csv(path)
        self.assertEqual(rows, read_csv(SKILLS / "research" / skill / "references/matrix.csv"))
        self.assertEqual(sum(r["F2初筛"] == "超限 50 kN" for r in rows), 3)

    def test_design(self):
        path = self.out / "plan.csv"
        self.cli("research-mining-experiment-design", "generate_design",
                 "examples/design.json", "--output", path)
        rows = read_csv(path)
        self.assertEqual(len(rows), 8)
        self.assertEqual(len({(r["material_group"], r["water_pct"], r["replicate"])
                              for r in rows}), 8)

    def test_profile(self):
        path = self.out / "profile.json"
        self.cli("research-mining-data-preparation", "profile_csv", "examples/monitoring.csv",
                 "--key", "point_id", "timestamp", "--time-column", "timestamp",
                 "--missing-token", "NA", "--output", path)
        profile = read_json(path)
        self.assertEqual((profile["rows"], profile["exact_duplicate_excess"]), (7, 1))

    def test_simulation(self):
        path = self.out / "comparison.json"
        self.cli("research-mining-simulation-analysis", "compare_cases", "examples/cases.csv",
                 "--baseline", "base", "--parameters", "stiffness", "lateral_ratio",
                 "--metrics", "displacement", "--output", path)
        cases = {r["case_id"]: r for r in read_json(path)["cases"]}
        self.assertEqual(cases["stiffness_high"]["metric_deltas"]["displacement"], -2)
        self.assertEqual(cases["joint_change"]["comparison_status"], "multiple_factors")
        self.assertEqual(cases["failed_case"]["comparison_status"], "not_completed")

    def test_diagram(self):
        path = self.out / "network.svg"
        self.cli("research-mining-diagram-design", "render_network",
                 "examples/network.json", "--output", path)
        labels = list(ET.parse(path).getroot().itertext())
        for name in ["入口", "主巷", "采区 A", "采区 B"]:
            self.assertIn(name, labels)

    def test_records(self):
        path = self.out / "index.json"
        data = self.out / "inputs"
        data.mkdir()
        for name in ["a", "b"]:
            (data / name).write_bytes(b"sample")
        self.cli("field-mining-records", "index_evidence", data, "--output", path)
        self.assertEqual(read_json(path)["byte_identical_groups"], [["a", "b"]])

    def test_monitoring(self):
        path = self.out / "events.json"
        self.cli("field-mining-monitoring", "detect_events", "examples/monitoring.csv",
                 "--threshold", "10", "--operator", "gt", "--max-gap-seconds", "90",
                 "--min-span-seconds", "120", "--unit", "mm", "--rule-id", "demo-only",
                 "--output", path)
        data = read_json(path)
        self.assertEqual([e["sample_count"] for e in data["events"]], [3, 1])
        self.assertEqual(data["point_coverage"]["P2"]["status"], "unavailable")

    def test_microseismic(self):
        path = self.out / "report"
        self.cli("field-microseismic-qc", "qc", "--events", "assets/events.csv",
                 "--shift", "assets/shift.json", "--out", path)
        audit = read_json(path / "audit.json")
        self.assertEqual(audit["records"], 15)
        self.assertEqual(audit["peak_ids"], ["M06"])
        self.assertEqual(audit["live_s"], 7 * 3600)
        self.assertIsNone(audit["hours"][5]["count"])
        self.assertIn("M06", (path / "report.html").read_text(encoding="utf-8"))
