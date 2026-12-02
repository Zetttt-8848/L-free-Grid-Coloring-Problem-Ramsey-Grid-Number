"""Correctness checks for color-blocking repair scores and source provenance."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from repair import _blocked_scores, run_repair
from verifier import check_grid


class BlockedScoreTests(unittest.TestCase):
    def test_different_colors_and_missing_support_do_not_ban(self):
        triple = [((0, 0), (1, 0), (1, 1))]
        literal_cell = {1: (0, 0), 2: (1, 0)}
        scores = _blocked_scores(triple, {1, 2}, literal_cell, {(0, 0): 0, (1, 0): 1})
        self.assertEqual(scores, {1: (0, Fraction(0)), 2: (0, Fraction(0))})
        scores = _blocked_scores(triple, {1}, literal_cell, {(0, 0): 0, (1, 0): 0})
        self.assertEqual(scores, {1: (0, Fraction(0))})

    def test_single_support_can_be_released_by_either_endpoint(self):
        scores = _blocked_scores(
            [((0, 0), (1, 0), (1, 1))], {1, 2},
            {1: (0, 0), 2: (1, 0)}, {(0, 0): 0, (1, 0): 0},
        )
        self.assertEqual(scores, {1: (1, Fraction(1)), 2: (1, Fraction(1))})

    def test_duplicate_support_does_not_inflate_score(self):
        triple = ((0, 0), (1, 0), (1, 1))
        scores = _blocked_scores(
            [triple, triple], {1, 2},
            {1: (0, 0), 2: (1, 0)}, {(0, 0): 0, (1, 0): 0},
        )
        self.assertEqual(scores, {1: (1, Fraction(1)), 2: (1, Fraction(1))})

    def test_two_independent_pairs_do_not_give_false_single_cell_release(self):
        # Both pairs forbid color 0 at (2, 2); removing just one endpoint of
        # either pair leaves the other pair's prohibition intact.
        triples = [((1, 1), (2, 1), (2, 2)), ((0, 0), (2, 0), (2, 2))]
        cells = {1: (1, 1), 2: (2, 1), 3: (0, 0), 4: (2, 0)}
        colors = {cell: 0 for cell in cells.values()}
        scores = _blocked_scores(triples, set(cells), cells, colors)
        self.assertEqual(scores, {lit: (0, Fraction(1, 2)) for lit in cells})
        # Recompute after relaxation: only the remaining complete pair bans it.
        scores = _blocked_scores(triples, {2, 3, 4}, cells, colors)
        self.assertEqual(scores[2], (0, Fraction(0)))
        self.assertEqual(scores[3], (1, Fraction(1)))
        self.assertEqual(scores[4], (1, Fraction(1)))

    def test_three_distinct_banned_colors_receive_higher_weight(self):
        # The common free cell (2, 2) occurs in all three possible L roles.
        triples = [
            ((1, 1), (2, 1), (2, 2)),
            ((1, 2), (2, 2), (2, 3)),
            ((2, 2), (3, 2), (3, 3)),
        ]
        cells = {1: (1, 1), 2: (2, 1), 3: (1, 2), 4: (2, 3), 5: (3, 2), 6: (3, 3)}
        colors = {cell: (lit - 1) // 2 for lit, cell in cells.items()}
        scores = _blocked_scores(triples, set(cells), cells, colors)
        self.assertEqual(scores, {lit: (3, Fraction(3)) for lit in cells})

    def test_small_sat_output_and_canonical_source_hash(self):
        source = [[0, 1], [1, 2]]
        result = run_repair(3, source, policy="blocked", solver_name="g4", rounds=2,
                            budget_conflicts=100, anchor="top_left", seed=11)
        self.assertEqual(result["status"], "SAT_REQUIRES_INDEPENDENT_VERIFICATION")
        self.assertEqual(check_grid(result["grid"], 3, 3), [])
        expected = hashlib.sha256(b"[[0,1],[1,2]]").hexdigest()
        self.assertEqual(result["source_grid_sha256"], expected)
        self.assertIsNone(result["source_file_sha256"])
        self.assertEqual(result["permanent_source_clauses"], 0)

    def test_cli_file_hash_is_present_in_checkpoint(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "source.json"
            output = Path(temporary) / "result.json"
            raw = b'{"grid": [[0]], "k": 3, "orientation": "paper-lower-left"}\n'
            source.write_bytes(raw)
            completed = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "repair.py"), "--n", "1",
                 "--input", str(source), "--output", str(output), "--policy", "blocked",
                 "--rounds", "1", "--budget-conflicts", "100"],
                capture_output=True, text=True, encoding="utf-8", timeout=10,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(result["source_file_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(result["source_grid_sha256"], hashlib.sha256(b"[[0]]").hexdigest())

    def test_invalid_candidate_is_explicit_and_full_cnf_repairs_it(self):
        source = [[0, 0], [0, 0]]
        with self.assertRaises(ValueError):
            run_repair(2, source, policy="blocked", solver_name="g4",
                       rounds=4, budget_conflicts=100)
        result = run_repair(2, source, policy="blocked", solver_name="g4",
                            rounds=4, budget_conflicts=100, candidate=True)
        self.assertTrue(result["candidate_input"])
        self.assertEqual(result["initial_source_violations"], 1)
        self.assertEqual(result["status"], "SAT_REQUIRES_INDEPENDENT_VERIFICATION")
        self.assertEqual(check_grid(result["grid"], 2, 3), [])
        self.assertNotEqual(result["grid"], source)
        self.assertEqual(result["trace"][0]["outcome"], "FROZEN_UNSAT")
        self.assertEqual(result["permanent_source_clauses"], 0)


if __name__ == "__main__":
    unittest.main()
