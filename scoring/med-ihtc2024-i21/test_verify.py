import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent
verify = runpy.run_path(str(ROOT / "verify.py"))["verify"]


class VerifyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = (ROOT / "baseline.txt").read_bytes()

    def run_verifier(self, raw):
        result = subprocess.run(
            [sys.executable, "-I", str(ROOT / "verify.py")],
            input=raw, capture_output=True, check=True, timeout=60,
        )
        self.assertEqual(result.stderr, b"")
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def check_rejection(self, raw, reason):
        result = self.run_verifier(raw)
        self.assertIs(result["valid"], False)
        self.assertIsNone(result["score"])
        self.assertIn(reason, result["message"])

    def test_baseline(self):
        result = self.run_verifier(self.baseline)
        self.assertIs(result["valid"], True)
        self.assertEqual(result["score"], 24187)

    def test_empty_submission(self):
        self.check_rejection(b"", "JSON timetable")

    def test_oversize_submission(self):
        self.check_rejection(b"x" * (256 * 1024 + 1), "byte limit")

    def test_duplicate_json_key(self):
        self.check_rejection(b'{"patients":[],"nurses":[],"nurses":[]}', "unique")

    def test_missing_mandatory_patient(self):
        self.check_rejection(b'{"patients":[],"nurses":[]}', "mandatory patient")

    def test_boolean_is_not_a_day(self):
        solution = json.loads(self.baseline)
        patient = next(p for p in solution["patients"] if type(p["admission_day"]) is int)
        patient["admission_day"] = True
        self.check_rejection(json.dumps(solution).encode(), "admission day")

    def test_uncovered_room(self):
        solution = json.loads(self.baseline)
        solution["nurses"] = []
        self.check_rejection(json.dumps(solution).encode(), "missing a nurse")

    def test_duplicate_room_coverage(self):
        solution = json.loads(self.baseline)
        assignment = next(a for n in solution["nurses"] for a in n["assignments"] if a["rooms"])
        assignment["rooms"].append(assignment["rooms"][0])
        self.check_rejection(json.dumps(solution).encode(), "more than one assignment")

    def test_tiny_schedule(self):
        shifts = ["early", "late", "night"]
        resident = {
            "gender": "A", "age_group": "youth", "length_of_stay": 2,
            "workload_produced": [2] * 6, "skill_level_required": [1] * 6,
        }
        patient = {
            **resident, "mandatory": True, "surgery_release_day": 0, "surgery_due_day": 1,
            "surgeon_id": "s0", "incompatible_room_ids": [], "surgery_duration": 10,
        }
        instance = {
            "days": 2, "shift_types": shifts, "age_groups": ["youth", "adult"],
            "rooms": [{"id": "r0", "capacity": 2}, {"id": "r1", "capacity": 1}],
            "operating_theaters": [{"id": t, "availability": [10, 10]} for t in ("t0", "t1")],
            "surgeons": [{"id": "s0", "max_surgery_time": [20, 20]}],
            "occupants": [{**resident, "id": "o0", "room_id": "r0"}],
            "patients": [
                {**patient, "id": "p0", "age_group": "adult",
                 "workload_produced": [3] * 3 + [9] * 3, "skill_level_required": [2] * 3 + [9] * 3},
                {**patient, "id": "p1", "surgery_release_day": 1},
                {**patient, "id": "p2", "mandatory": False},
            ],
            "nurses": [
                {"id": f"n{i}", "skill_level": 1,
                 "working_shifts": [{"day": d, "shift": s, "max_load": 4} for d in range(2)]}
                for i, s in enumerate(shifts)
            ],
            "weights": {
                "room_mixed_age": 2, "room_nurse_skill": 3, "continuity_of_care": 5,
                "nurse_eccessive_workload": 7, "open_operating_theater": 11,
                "surgeon_transfer": 13, "patient_delay": 17, "unscheduled_optional": 19,
            },
        }
        solution = {
            "patients": [
                {"id": "p0", "admission_day": 1, "room": "r0", "operating_theater": "t0"},
                {"id": "p1", "admission_day": 1, "room": "r1", "operating_theater": "t1"},
            ],
            "nurses": [
                {"id": f"n{i}", "assignments": [
                    {"day": 0, "shift": s, "rooms": ["r0"]},
                    {"day": 1, "shift": s, "rooms": ["r0", "r1"]},
                ]}
                for i, s in enumerate(shifts)
            ],
        }
        # Age spread, skill deficit, distinct nurses, load excess, open theaters,
        # transfers, day of delay, and one postponed optional patient.
        self.assertEqual(verify(instance, solution), 2 + 9 + 45 + 63 + 22 + 13 + 17 + 19)


if __name__ == "__main__":
    unittest.main()
