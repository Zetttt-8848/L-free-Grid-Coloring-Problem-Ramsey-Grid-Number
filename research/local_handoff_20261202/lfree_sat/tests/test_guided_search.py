"""Independent checks for the local-search / SAT feedback boundary.

Scripted backends exercise control flow only; their synthetic cores are not
mathematical evidence. The real n=3 test checks returned cores by exhaustive
completion with verifier.py, without using the SAT encoding to check them.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import guided_search
from local_search import _State, run_local
from solver import Encoding
from verifier import check_grid


def scripted_solver(outcomes, core_function=None):
    """No add_clause API: persistent source-color writes would fail visibly."""
    class ScriptedSolver:
        instances = []

        def __init__(self, *, name, bootstrap_with):
            self.name = name
            self.bootstrap = [list(clause) for clause in bootstrap_with]
            self.calls = []
            self.budgets = []
            self.core_calls = 0
            self.__class__.instances.append(self)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def set_phases(self, phases):
            self.phases = list(phases)

        def conf_budget(self, budget):
            self.budgets.append(budget)

        def accum_stats(self):
            return {"conflicts": len(self.calls), "decisions": 0}

        def solve_limited(self, *, assumptions):
            self.calls.append(list(assumptions))
            if len(self.calls) > len(outcomes):
                raise AssertionError("unexpected primary SAT call")
            return outcomes[len(self.calls) - 1]

        def get_core(self):
            self.core_calls += 1
            if outcomes[len(self.calls) - 1] is not False:
                raise AssertionError("only actual False has an assumption core")
            return core_function(self) if core_function else self.calls[-1][:2]

    return ScriptedSolver


class CoreBoundaryTests(unittest.TestCase):
    def test_decode_preserves_exact_colors_and_deduplicates_literals(self):
        self.assertEqual(
            guided_search.decode_core([6, 1, 6], [1, 6, 9], 2),
            ((0, 0), (1, 2)),
        )

    def test_decode_rejects_bad_types_signs_ranges_and_nonassumptions(self):
        for core, assumptions in (
            ([], [1]), ([True], [1]), ([1.0], [1]), (["1"], [1]),
            ([0], [0]), ([-1], [-1]), ([13], [13]), ([2], [1]),
            ([1, 2], [1, 2]),
        ):
            with self.subTest(core=core, assumptions=assumptions):
                with self.assertRaises(ValueError):
                    guided_search.decode_core(core, assumptions, 2)

    def test_geometric_release_hits_every_current_violated_L(self):
        rng = random.Random(2401)
        for n in (1, 2, 3, 5, 8):
            for _ in range(5):
                state = _State(n, [rng.randrange(3) for _ in range(n*n)])
                before = state.colors[:]
                released = guided_search.cover_bad_triples(state, rng)
                self.assertTrue(released <= set(range(n*n)))
                self.assertTrue(all(released.intersection(state.triples[i]) for i in state.bad))
                self.assertEqual(state.colors, before)
                if not state.bad:
                    self.assertEqual(released, set())


class GuidedControlFlowTests(unittest.TestCase):
    def test_timeout_never_requests_or_records_a_core(self):
        fake = scripted_solver([None, None])
        with patch.object(guided_search, "Solver", fake):
            result = guided_search.run_guided(
                4, [[0]*4 for _ in range(4)], epochs=2, epoch_steps=0,
                sat_calls=1, conflicts=7, seconds=60, anchor="top_left",
            )
        self.assertEqual(fake.instances[0].core_calls, 0)
        self.assertEqual(result["cores"], [])
        self.assertEqual(result["budget_calls"], 2)
        self.assertEqual(result["core_weight_updates"], 0)
        self.assertTrue(all(call["outcome"] == "BUDGET"
                            for epoch in result["trace"] for call in epoch["calls"]))
        self.assertFalse(result["nonexistence_certified"])

    def test_formula_unchanged_and_one_solver_reused_across_epochs(self):
        fake = scripted_solver([False, None, False, None])
        with patch.object(guided_search, "Solver", fake):
            result = guided_search.run_guided(
                4, [[0]*4 for _ in range(4)], mode="no_feedback",
                epochs=2, epoch_steps=0, sat_calls=2, conflicts=7,
                seconds=60, anchor="top_left",
            )
        self.assertEqual(len(fake.instances), 1)
        instance = fake.instances[0]
        self.assertEqual(instance.bootstrap, Encoding(4, amo=True, symmetry="none").clauses)
        self.assertEqual(len(instance.calls), 4)
        self.assertEqual(instance.core_calls, 2)
        self.assertEqual(instance.budgets, [7]*4)
        self.assertEqual(result["permanent_source_clauses"], 0)
        self.assertTrue(result["same_solver_all_epochs"])
        self.assertEqual(result["active_feedback_cores"], 0)
        for epoch in result["trace"]:
            self.assertEqual([call["outcome"] for call in epoch["calls"]],
                             ["FROZEN_UNSAT", "BUDGET"])
            first, second = epoch["calls"]
            self.assertEqual(second["frozen"], first["frozen"] - 1)
            self.assertIn(first["core_release"], second["released"])

    def test_empty_core_is_uncertified_and_not_a_feedback_penalty(self):
        fake = scripted_solver([False], lambda solver: [])
        with patch.object(guided_search, "Solver", fake):
            result = guided_search.run_guided(
                4, [[0]*4 for _ in range(4)], epochs=3, epoch_steps=0,
                sat_calls=2, seconds=60,
            )
        self.assertEqual(result["status"], "SOLVER_UNSAT_UNCERTIFIED")
        self.assertEqual(len(fake.instances[0].calls), 1)
        self.assertEqual(result["cores"], [])
        self.assertEqual(result["active_feedback_cores"], 0)
        self.assertFalse(result["nonexistence_certified"])
        self.assertEqual(result["trace"][0]["calls"][0]["outcome"], "EMPTY_CORE_UNCERTIFIED")

    def test_out_of_assumption_core_is_rejected(self):
        fake = scripted_solver([False], lambda solver: [-1])
        with patch.object(guided_search, "Solver", fake):
            with self.assertRaises(ValueError):
                guided_search.run_guided(4, [[0]*4 for _ in range(4)],
                                         epochs=1, epoch_steps=0, seconds=60)

    def test_pre_feedback_local_trajectory_matches_original_local_search(self):
        # N=12 and a deliberately short trajectory avoids a trivial solution.
        n, seed, steps = 12, 581, 20
        source = [[0]*n for _ in range(n)]
        reference = run_local(n, source, seed=seed, steps=steps,
                              anchor="top_left", weight_interval=7)
        results = []
        for mode in ("local", "no_feedback", "feedback"):
            fake = scripted_solver([None])
            with patch.object(guided_search, "Solver", fake):
                result = guided_search.run_guided(
                    n, source, seed=seed, mode=mode, epochs=1, epoch_steps=steps,
                    sat_calls=1, seconds=60, anchor="top_left", weight_interval=7,
                )
            self.assertEqual(result["grid"], reference["grid"])
            self.assertEqual(result["best_violations"], reference["best_violations"])
            self.assertEqual(result["final_local_violations"], reference["final_violations"])
            self.assertEqual(result["steps"], steps)
            self.assertEqual(result["core_guided_moves"], 0)
            self.assertEqual(result["score_changed_moves"], 0)
            results.append(result)
        self.assertEqual([row["sat_calls"] for row in results], [0, 1, 1])

    def test_checkpoint_matches_returned_final_result(self):
        fake = scripted_solver([None])
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory)/"run.json"
            with patch.object(guided_search, "Solver", fake):
                result = guided_search.run_guided(
                    4, [[0]*4 for _ in range(4)], epochs=1, epoch_steps=0,
                    seconds=60, checkpoint_path=checkpoint,
                )
            self.assertEqual(json.loads(checkpoint.read_text(encoding="utf-8")), result)
            self.assertFalse(checkpoint.with_suffix(".json.tmp").exists())


class RealCoreSoundnessTests(unittest.TestCase):
    def test_n3_nonlocal_core_has_no_completion_by_independent_enumeration(self):
        # Releasing only the center leaves three differently colored pairs
        # forbidding all its colors. No entirely frozen geometric L is bad.
        source = [[0, 1, 0], [0, 0, 1], [1, 2, 2]]
        self.assertEqual(len(check_grid(source, 3, 3)), 1)
        self.assertEqual(check_grid([[0,1,2], [1,2,0], [2,0,1]], 3, 3), [])
        for backend in ("g4", "cadical195"):
            with self.subTest(backend=backend):
                result = guided_search.run_guided(
                    3, source, seed=3, solver_name=backend, epochs=1,
                    epoch_steps=0, sat_calls=1, conflicts=1000, seconds=60,
                    anchor="top_left",
                )
                self.assertEqual(result["trace"][0]["calls"][0]["released"], [4])
                self.assertEqual(result["trace"][0]["calls"][0]["outcome"], "FROZEN_UNSAT")
                self.assertEqual(result["unique_cores"], 1)
                self.assertEqual(result["active_feedback_cores"], 1)
                self.assertEqual(result["feedback_violated_cores"], 1)
                self.assertFalse(result["nonexistence_certified"])
                for core in result["cores"]:
                    fixed = dict(core)
                    self.assertNotIn(4, fixed)
                    self.assertTrue(all(source[v//3][v%3] == color for v, color in core))
                    free = [v for v in range(9) if v not in fixed]
                    for colors in itertools.product(range(3), repeat=len(free)):
                        candidate = [fixed.get(v, 0) for v in range(9)]
                        for v, color in zip(free, colors):
                            candidate[v] = color
                        grid = [candidate[r*3:(r+1)*3] for r in range(3)]
                        self.assertTrue(check_grid(grid, 3, 3),
                                        "reported UNSAT core has a valid completion")


if __name__ == "__main__":
    unittest.main()
