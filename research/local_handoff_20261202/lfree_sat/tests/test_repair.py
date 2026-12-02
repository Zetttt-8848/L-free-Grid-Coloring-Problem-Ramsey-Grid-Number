"""Repair control-flow checks and tiny independently checked SAT witnesses.

These tests do not benchmark performance.  Synthetic solver answers exercise
status handling; real Hitman is used to check minimum-cardinality refreezing.
Only the final tiny-witness test asks real SAT backends to solve a grid.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import hs_repair
import repair
from solver import Encoding
from verifier import check_grid


SOURCE = [[0, 0], [1, 1]]


def scripted_solver(outcomes, core_function=None):
    """A deliberately tiny backend; absence of add_clause guards assumptions."""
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
            pass

        def set_phases(self, phases):
            self.phases = list(phases)

        def conf_budget(self, budget):
            self.budgets.append(budget)

        def accum_stats(self):
            return {"conflicts": len(self.calls), "decisions": 0}

        def solve_limited(self, *, assumptions):
            self.calls.append(list(assumptions))
            if len(self.calls) > len(outcomes):
                raise AssertionError("unexpected extra primary solver call")
            return outcomes[len(self.calls) - 1]

        def get_core(self):
            self.core_calls += 1
            if outcomes[len(self.calls) - 1] is not False:
                raise AssertionError("a timeout or SAT call has no UNSAT core")
            return core_function(self) if core_function else self.calls[-1][:2]

    return ScriptedSolver


class MonotoneRepairTests(unittest.TestCase):
    def test_frozen_core_is_not_global_unsat_and_assumptions_stay_temporary(self):
        for policy in ("random", "structural"):
            with self.subTest(policy=policy):
                fake = scripted_solver([False, None])
                with patch.object(repair, "Solver", fake):
                    result = repair.run_repair(
                        4, SOURCE, rounds=2, budget_conflicts=7,
                        anchor="top_left", policy=policy,
                    )
                self.assertEqual(result["status"], "NO_WITNESS_WITHIN_BUDGET")
                self.assertFalse(result["nonexistence_certified"])
                self.assertIsNone(result["grid"])
                self.assertEqual(
                    [record["outcome"] for record in result["trace"]],
                    ["FROZEN_UNSAT", "BUDGET_EXHAUSTED"],
                )
                self.assertEqual(len(fake.instances), 1)
                instance = fake.instances[0]
                self.assertEqual([len(call) for call in instance.calls], [4, 3])
                self.assertEqual(instance.core_calls, 1)
                self.assertEqual(instance.budgets, [7, 7])
                # No frozen source colors entered the permanent formula.
                self.assertEqual(instance.bootstrap, Encoding(4, amo=True, symmetry="none").clauses)
                self.assertEqual(result["permanent_source_clauses"], 0)

    def test_timeout_does_not_request_or_record_a_core(self):
        fake = scripted_solver([None])
        with patch.object(repair, "Solver", fake):
            result = repair.run_repair(4, SOURCE, rounds=1, budget_conflicts=1)
        self.assertEqual(fake.instances[0].core_calls, 0)
        self.assertIsNone(result["trace"][0]["core_size"])
        self.assertNotIn("core_cells", result["trace"][0])
        self.assertFalse(result["nonexistence_certified"])

    def test_empty_core_is_explicitly_uncertified(self):
        fake = scripted_solver([False], lambda solver: [])
        with patch.object(repair, "Solver", fake):
            result = repair.run_repair(4, SOURCE, rounds=3, budget_conflicts=1)
        self.assertEqual(result["status"], "SOLVER_UNSAT_UNCERTIFIED")
        self.assertFalse(result["nonexistence_certified"])
        self.assertEqual(len(result["trace"]), 1)


class HittingSetRepairTests(unittest.TestCase):
    def test_intersecting_cores_can_refreeze_an_earlier_released_cell(self):
        def next_core(solver):
            if len(solver.calls) == 1:
                return solver.calls[0][:2]
            first_core = set(solver.calls[0][:2])
            frozen = solver.calls[-1]
            retained = next(literal for literal in frozen if literal in first_core)
            extra = next(literal for literal in frozen if literal not in first_core)
            return [retained, extra]

        fake = scripted_solver([False, False, None], next_core)
        # Keep actual Hitman/RC2: the two cores share one cell, so their minimum
        # hitting set has size one but must differ from the first chosen set.
        with patch.object(hs_repair, "Solver", fake):
            result = hs_repair.run_hs_repair(
                4, SOURCE, rounds=5, budget_conflicts=5, anchor="top_left",
            )
        trace = result["trace"]
        self.assertEqual(result["status"], "BUDGET")
        self.assertEqual([record["hitting_set_size"] for record in trace], [0, 1, 1])
        self.assertEqual(trace[2]["refrozen_count"], 1)
        self.assertEqual(trace[2]["newly_unfrozen_count"], 1)
        self.assertEqual(result["core_count"], 2)
        self.assertEqual([record["core_count"] for record in trace], [1, 2, 2])
        self.assertFalse(trace[2]["core_added"])
        self.assertIsNone(trace[2]["core_size"])
        self.assertFalse(result["nonexistence_certified"])
        self.assertEqual(len(fake.instances), 1)
        self.assertEqual(fake.instances[0].core_calls, 2)
        self.assertEqual(fake.instances[0].bootstrap, Encoding(4, amo=True, symmetry="none").clauses)

    def test_none_adds_no_hitting_constraint(self):
        fake = scripted_solver([None])
        with patch.object(hs_repair, "Solver", fake):
            result = hs_repair.run_hs_repair(4, SOURCE, rounds=5, budget_conflicts=1)
        self.assertEqual(result["status"], "BUDGET")
        self.assertEqual(result["core_count"], 0)
        self.assertEqual(result["hitting_set_size"], 0)
        self.assertFalse(result["trace"][0]["core_added"])
        self.assertEqual(fake.instances[0].core_calls, 0)
        self.assertFalse(result["nonexistence_certified"])

    def test_frozen_core_at_round_limit_is_not_global_unsat(self):
        fake = scripted_solver([False])
        with patch.object(hs_repair, "Solver", fake):
            result = hs_repair.run_hs_repair(4, SOURCE, rounds=1, budget_conflicts=1)
        self.assertEqual(result["status"], "NO_WITNESS_WITHIN_BUDGET")
        self.assertEqual(result["trace"][0]["outcome"], "FROZEN_UNSAT")
        self.assertEqual(result["core_count"], 1)
        self.assertFalse(result["nonexistence_certified"])
        self.assertIsNone(result["grid"])

    def test_empty_core_is_explicitly_uncertified(self):
        fake = scripted_solver([False], lambda solver: [])
        with patch.object(hs_repair, "Solver", fake):
            result = hs_repair.run_hs_repair(4, SOURCE, rounds=3, budget_conflicts=1)
        self.assertEqual(result["status"], "SOLVER_UNSAT_UNCERTIFIED")
        self.assertEqual(result["core_count"], 0)
        self.assertFalse(result["nonexistence_certified"])


class SharedRepairTests(unittest.TestCase):
    def test_budget_and_round_parameters_require_positive_integers(self):
        for run in (repair.run_repair, hs_repair.run_hs_repair):
            for parameter in ("budget_conflicts", "rounds"):
                for value in (0, -1, True, 1.5):
                    with self.subTest(method=run.__name__, parameter=parameter, value=value):
                        with self.assertRaises(ValueError):
                            run(4, SOURCE, **{parameter: value})

    def test_checkpoint_is_complete_json_matching_returned_result(self):
        for module, run in ((repair, repair.run_repair), (hs_repair, hs_repair.run_hs_repair)):
            with self.subTest(method=run.__name__), tempfile.TemporaryDirectory() as directory:
                checkpoint = Path(directory) / "run.json"
                fake = scripted_solver([None])
                with patch.object(module, "Solver", fake):
                    result = run(4, SOURCE, rounds=1, budget_conflicts=1, checkpoint_path=checkpoint)
                self.assertEqual(json.loads(checkpoint.read_text(encoding="utf-8")), result)
                self.assertFalse(checkpoint.with_name("run.json.tmp").exists())

    def test_real_tiny_sat_witnesses_pass_independent_verifier(self):
        for run in (repair.run_repair, hs_repair.run_hs_repair):
            for backend in ("g4", "cadical195"):
                with self.subTest(method=run.__name__, backend=backend):
                    result = run(
                        4, SOURCE, solver_name=backend, rounds=3,
                        budget_conflicts=100, anchor="top_left", seed=0,
                    )
                    self.assertEqual(result["status"], "SAT_REQUIRES_INDEPENDENT_VERIFICATION")
                    self.assertEqual(check_grid(result["grid"], 4, 3), [])
                    self.assertEqual([row[:2] for row in result["grid"][:2]], SOURCE)


if __name__ == "__main__":
    unittest.main()
