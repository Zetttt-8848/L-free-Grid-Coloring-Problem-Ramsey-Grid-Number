"""Checkpoint correctness tests; no performance measurements or long solves."""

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
from verifier import check_grid


SOURCE = [[0, 0], [1, 1]]


def fake_backend(on_solve=None):
    class Fake:
        def __init__(self, **kwargs):
            self.calls = []

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def set_phases(self, phases):
            pass

        def conf_budget(self, budget):
            pass

        def accum_stats(self):
            return {"conflicts": len(self.calls), "decisions": 0}

        def solve_limited(self, *, assumptions):
            if on_solve:
                on_solve(len(self.calls))
            self.calls.append(list(assumptions))
            return False if len(self.calls) <= 2 else None

        def get_core(self):
            if len(self.calls) == 1:
                return self.calls[0][:2]
            first_core = set(self.calls[0][:2])
            retained = next(lit for lit in self.calls[-1] if lit in first_core)
            extra = next(lit for lit in self.calls[-1] if lit not in first_core)
            return [retained, extra]

    return Fake


def substantive_trace(trace):
    """Compare search decisions without unstable elapsed-time observations."""
    return [{key: value for key, value in record.items()
             if key not in ("hitman_seconds", "solve_seconds")}
            for record in trace]


class CheckpointTests(unittest.TestCase):
    def test_throttling_preserves_records_and_zero_restores_high_frequency(self):
        results = {}
        writes = {}
        original_write = hs_repair._write_result
        with tempfile.TemporaryDirectory() as directory:
            for interval in (0, 3600):
                checkpoint = Path(directory) / f"interval{interval}.json"
                observed_writes = []

                def tracked_write(path, result):
                    observed_writes.append((result["status"], len(result["trace"])))
                    original_write(path, result)

                with patch.object(hs_repair, "Solver", fake_backend()), \
                        patch.object(hs_repair, "_write_result", tracked_write):
                    result = hs_repair.run_hs_repair(
                        4, SOURCE, rounds=5, budget_conflicts=5, anchor="top_left",
                        checkpoint_path=checkpoint, checkpoint_interval=interval,
                    )
                writes[interval] = observed_writes
                results[interval] = result
                events = [json.loads(line) for line in checkpoint.with_suffix(".trace.jsonl").read_text().splitlines()]
                self.assertEqual([event["round"] for event in events], [1, 2, 3])
                self.assertEqual({event["run_id"] for event in events}, {result["run_id"]})
                self.assertEqual([event["record"] for event in events], result["trace"])
                self.assertEqual(json.loads(checkpoint.read_text()), result)
                self.assertEqual(result["trace_log_completed_rounds"], 3)
                self.assertEqual(result["snapshot_completed_rounds"], 3)
                self.assertEqual(result["completed_rounds"], 3)
                self.assertEqual(result["status"], "BUDGET")
                self.assertFalse(checkpoint.with_name(checkpoint.name + ".tmp").exists())

        self.assertEqual(substantive_trace(results[0]["trace"]), substantive_trace(results[3600]["trace"]))
        self.assertGreater(len(writes[0]), len(writes[3600]))
        # Even though no interval elapsed, termination forced a complete save.
        self.assertEqual([entry for entry in writes[3600] if entry[0] == "RUNNING"], [("RUNNING", 0)])
        self.assertEqual(writes[3600][-1], ("BUDGET", 3))

    def test_completed_round_is_flushed_while_full_snapshot_remains_older(self):
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "run.json"
            trace_path = checkpoint.with_suffix(".trace.jsonl")

            def on_solve(completed):
                # Opening a separate reader before the next solve tests flush,
                # rather than relying on file close at ordinary termination.
                lines = trace_path.read_text().splitlines()
                self.assertEqual(len(lines), completed)
                snapshot = json.loads(checkpoint.read_text())
                self.assertEqual(snapshot["snapshot_completed_rounds"], 0)
                self.assertEqual(snapshot["trace"], [])
                self.assertTrue(all(json.loads(line)["run_id"] == snapshot["run_id"] for line in lines))

            with patch.object(hs_repair, "Solver", fake_backend(on_solve)):
                result = hs_repair.run_hs_repair(
                    4, SOURCE, rounds=5, budget_conflicts=5,
                    checkpoint_path=checkpoint, checkpoint_interval=3600,
                )
            self.assertEqual(result["completed_rounds"], 3)

    def test_abrupt_stop_leaves_flushed_completed_round_for_recovery(self):
        class StopNow(Exception):
            pass

        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "stopped.json"

            def on_solve(completed):
                if completed == 1:
                    raise StopNow()

            with patch.object(hs_repair, "Solver", fake_backend(on_solve)):
                with self.assertRaises(StopNow):
                    hs_repair.run_hs_repair(
                        4, SOURCE, rounds=5, budget_conflicts=5,
                        checkpoint_path=checkpoint, checkpoint_interval=3600,
                    )
            snapshot = json.loads(checkpoint.read_text())
            lines = checkpoint.with_suffix(".trace.jsonl").read_text().splitlines()
            self.assertEqual(snapshot["snapshot_completed_rounds"], 0)
            self.assertEqual(len(lines), 1)
            event = json.loads(lines[0])
            self.assertEqual(event["run_id"], snapshot["run_id"])
            self.assertEqual(event["round"], 1)
            self.assertEqual(event["record"]["outcome"], "FROZEN_UNSAT")

    def test_sat_is_force_saved_and_independently_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "sat.json"
            result = hs_repair.run_hs_repair(
                4, SOURCE, solver_name="cadical195", rounds=3, budget_conflicts=100,
                checkpoint_path=checkpoint, checkpoint_interval=3600,
            )
            saved = json.loads(checkpoint.read_text())
            self.assertEqual(saved, result)
            self.assertEqual(saved["status"], "SAT_REQUIRES_INDEPENDENT_VERIFICATION")
            self.assertEqual(check_grid(saved["grid"], 4, 3), [])
            event = json.loads(checkpoint.with_suffix(".trace.jsonl").read_text())
            self.assertEqual(event["record"]["outcome"], "SAT")

    def test_interval_rejects_invalid_values(self):
        for value in (-1, float("nan"), float("inf"), True, "0.5"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                hs_repair.run_hs_repair(4, SOURCE, checkpoint_interval=value)


if __name__ == "__main__":
    unittest.main()
