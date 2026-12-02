import hashlib
import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from feedback_evidence_audit import audit_runs, independent_cnf
from pysat.solvers import Solver
from verifier import check_grid


class FeedbackEvidenceAuditTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.folder = self.root / "results" / "fixture"
        source = self.folder / "source"
        source.mkdir(parents=True)
        grid = [[0, 0], [0, 0]]
        input_data = {"grid": grid, "orientation": "paper-lower-left"}
        input_path = source / "input_s0.json"
        input_path.write_text(json.dumps(input_data), encoding="utf-8")
        grid_digest = hashlib.sha256(
            json.dumps(grid, separators=(",", ":")).encode()
        ).hexdigest()
        # This is exactly the only directed L in a 2-by-2 grid.  Freeing cell
        # 1 leaves its other three cells frozen, giving an immediate core.
        core = [[0, 0], [2, 0], [3, 0]]
        self.worker = {
            "method": "alternating_local_sat_core_feedback",
            "orientation": "paper-lower-left", "n": 2, "k": 3,
            "seed": 0, "mode": "feedback", "source_n": 2,
            "source_grid_sha256": grid_digest,
            "grid": grid, "best_violations": 1, "independent_residual": 1,
            "nonexistence_certified": False, "independently_verified": False,
            "cores": [core], "unique_cores": 1, "epochs_completed": 1,
            "trace": [{
                "epoch": 0, "local_steps": 0, "core_guided_moves": 0,
                "score_changed_moves": 0,
                "calls": [{
                    "attempt": 0, "outcome": "FROZEN_UNSAT", "core_id": 0,
                    "core_size": 3, "core_release": 0,
                    "released": [1], "frozen": 3,
                }],
            }],
            "steps": 0, "sat_calls": 1, "unsat_calls": 1, "budget_calls": 0,
            "core_guided_moves": 0, "score_changed_moves": 0,
            "repeated_cores": 0, "core_weight_updates": 1,
            "active_feedback_cores": 1, "feedback_violated_cores": 1,
            "status": "NO_WITNESS_WITHIN_BUDGET",
        }
        self.summary = {
            "run_id": "fixture",
            "source_hashes": {
                "input_s0.json": hashlib.sha256(input_path.read_bytes()).hexdigest(),
            },
            "rows": [{
                "label": "candidate", "seed": 0,
                "mode": "feedback", "best_violations": 1,
            }],
        }
        self.write_worker(self.worker)
        self.write_summary()

    def write_worker(self, worker, label="candidate"):
        (self.folder / f"{label}.json").write_text(
            json.dumps(worker), encoding="utf-8"
        )

    def write_summary(self):
        (self.folder / "summary.json").write_text(
            json.dumps(self.summary), encoding="utf-8"
        )

    def audit(self):
        return audit_runs(self.root, ["fixture"])

    def test_all_81_two_by_two_colorings_match_independent_cnf(self):
        clauses, geometric_count = independent_cnf(2)
        self.assertEqual(geometric_count, 1)
        self.assertEqual(len(clauses), 19)
        checked = valid = 0
        with Solver(name="g3", bootstrap_with=clauses) as sat:
            for colors in itertools.product(range(3), repeat=4):
                grid = [list(colors[:2]), list(colors[2:])]
                expected = not check_grid(grid, 2, 3)
                result = sat.solve(assumptions=[
                    3*cell + color + 1 for cell, color in enumerate(colors)
                ])
                self.assertEqual(result, expected, colors)
                checked += 1
                valid += int(expected)
        self.assertEqual(checked, 81)
        self.assertEqual(valid, 72)

    def test_complete_worker_source_summary_fixture_passes(self):
        result = self.audit()
        self.assertTrue(result["verdict"].startswith("PASS:"))
        self.assertEqual(result["workers_checked"], 1)
        self.assertEqual(result["stored_cores"], 1)
        self.assertEqual(result["unique_core_entailments_checked"], 1)
        self.assertEqual(result["source_files_checked"], 1)
        self.assertEqual(result["valid_witnesses_checked"], 0)
        self.assertEqual(result["sat_calls"], 1)
        self.assertEqual(result["unsat_calls"], 1)
        self.assertEqual(result["frozen_unsat_calls"], 1)
        self.assertEqual(result["budget_calls"], 0)
        self.assertEqual(result["rows"][0]["residual"], 1)
        self.assertEqual(result["runs"]["fixture"]["feedback_workers_with_cores"], 1)
        self.assertFalse(result["new_21_grid_found"])

    def test_fabricated_satisfiable_core_is_rejected(self):
        self.worker["cores"] = [[[0, 0]]]
        self.worker["trace"][0]["calls"][0]["core_size"] = 1
        self.write_worker(self.worker)
        with self.assertRaisesRegex(ValueError, "core is not entailed"):
            self.audit()

    def test_incorrect_saved_residual_is_rejected(self):
        self.worker["best_violations"] = 0
        self.write_worker(self.worker)
        with self.assertRaisesRegex(ValueError, "saved residual differs"):
            self.audit()

    def test_incorrect_unsat_counter_is_rejected(self):
        self.worker["unsat_calls"] = 0
        self.write_worker(self.worker)
        with self.assertRaisesRegex(ValueError, "unsat_calls total differs"):
            self.audit()

    def test_source_snapshot_hash_tampering_is_rejected(self):
        path = self.folder / "source" / "input_s0.json"
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source hash mismatch"):
            self.audit()

    def test_stored_core_count_distinguishes_cross_worker_deduplication(self):
        self.write_worker(self.worker, label="second_candidate")
        second_row = dict(self.summary["rows"][0], label="second_candidate")
        self.summary["rows"].append(second_row)
        self.write_summary()
        result = self.audit()
        self.assertEqual(result["workers_checked"], 2)
        self.assertEqual(result["stored_cores"], 2)
        self.assertEqual(result["unique_core_entailments_checked"], 1)
        self.assertEqual(result["source_files_checked"], 1)
        self.assertEqual(result["unsat_calls"], 2)
        self.assertEqual(result["core_weight_updates"], 2)


if __name__ == "__main__":
    unittest.main()
