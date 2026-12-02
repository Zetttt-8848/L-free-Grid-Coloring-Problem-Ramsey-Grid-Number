"""Exact strategy equivalence for cached and reference core costs.

These are correctness checks, not speed comparisons. The bounded integrated
check fixes recoloring/SAT work and ignores elapsed times in its comparison.
"""
from __future__ import annotations

import json
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core_feedback import CoreFeedback as Reference
from core_feedback_fast import CoreFeedback as Cached
import guided_search


def exact_cost(colors, cores, weights):
    return sum(weight for core, weight in zip(cores, weights)
               if all(colors[cell] == required for cell, required in core))


def without_timings(value):
    if isinstance(value, dict):
        return {key: without_timings(item) for key, item in value.items()
                if "seconds" not in key}
    if isinstance(value, list):
        return [without_timings(item) for item in value]
    return value


class CachedCoreEquivalenceTests(unittest.TestCase):
    def assert_equivalent(self, ref, fast, sample_seed=137):
        for name in ("colors", "cores", "weights", "mismatches", "incident",
                     "bad", "_bad_position", "_index", "weighted_violations"):
            self.assertEqual(getattr(ref, name), getattr(fast, name), name)
        ref.check()
        fast.check()
        baseline = exact_cost(ref.colors, ref.cores, ref.weights)
        self.assertEqual(ref.evaluate(), baseline)
        self.assertEqual(fast.evaluate(), baseline)
        for cell, old in enumerate(ref.colors):
            for new in range(3):
                changed = ref.colors[:]
                changed[cell] = new
                expected = exact_cost(changed, ref.cores, ref.weights) - baseline
                self.assertEqual(ref.delta(cell, new), expected)
                self.assertEqual(fast.delta(cell, new), expected)
        ref_rng, fast_rng = random.Random(sample_seed), random.Random(sample_seed)
        for _ in range(4):
            self.assertEqual(ref.candidate_moves(ref_rng), fast.candidate_moves(fast_rng))
        self.assertEqual(ref_rng.getstate(), fast_rng.getstate())

    def test_randomized_mutations_match_every_cost_and_seeded_selection(self):
        rng = random.Random(937151)
        colors = [rng.randrange(3) for _ in range(19)]
        ref = Reference(colors, max_cores=32, max_weight=7, weight=3)
        fast = Cached(colors, max_cores=32, max_weight=7, weight=3)
        for step in range(360):
            if step % 23 == 0:
                colors = [rng.randrange(3) for _ in colors]
                ref.reset_colors(colors)
                fast.reset_colors(colors)
            if step % 2 == 0:
                if ref.cores and rng.random() < .4:
                    core = list(rng.choice(ref.cores))
                    rng.shuffle(core)
                    if rng.random() < .5:
                        core.append(core[0])
                else:
                    cells = rng.sample(range(len(colors)), rng.randrange(1, len(colors)+1))
                    core = [(v, ref.colors[v] if rng.random() < .9 else rng.randrange(3))
                            for v in cells]
                weight = rng.randrange(1, 10)
                self.assertEqual(ref.add(core, weight), fast.add(core, weight))
            cell, new = rng.randrange(len(colors)), rng.randrange(3)
            old = ref.colors[cell]
            ref.recolor(cell, old, new)
            fast.recolor(cell, old, new)
            self.assert_equivalent(ref, fast, sample_seed=step)

    def test_long_core_zero_one_two_mismatch_and_duplicate_weight_updates(self):
        ref = Reference([0]*128, max_weight=23)
        fast = Cached([0]*128, max_weight=23)
        core = [(v, 0) for v in range(128)]
        self.assertEqual(ref.add(core, 3), fast.add(core, 3))
        for cell, old, new in ((0,0,1), (1,0,2), (0,1,2), (1,2,0), (0,2,0), (0,0,0)):
            ref.recolor(cell, old, new)
            fast.recolor(cell, old, new)
            self.assertEqual(ref.add(core, 5), fast.add(core, 5))
            self.assert_equivalent(ref, fast)
        self.assertFalse(ref.add(core, 1))
        self.assertFalse(fast.add(core, 1))

    def test_bad_swap_order_is_identical_after_repeated_removals(self):
        ref, fast = Reference([0]*3), Cached([0]*3)
        for cell in range(3):
            ref.add([(cell, 0)])
            fast.add([(cell, 0)])
        for cell, old, new in ((1,0,1), (0,0,2), (1,1,0), (0,2,0), (2,0,1)):
            ref.recolor(cell, old, new)
            fast.recolor(cell, old, new)
            self.assert_equivalent(ref, fast)

    def test_disabled_capacity_and_copied_reset_colors(self):
        source = [0,1,2]
        ref, fast = Reference(source, max_cores=0), Cached(source, max_cores=0)
        source[0] = 2
        self.assertFalse(ref.add([(0,0)]))
        self.assertFalse(fast.add([(0,0)]))
        replacement = [1,0,2]
        ref.reset_colors(replacement)
        fast.reset_colors(replacement)
        replacement[0] = 0
        self.assert_equivalent(ref, fast)

    def test_delta_does_not_iterate_incident_cores(self):
        class NoIteration:
            def __iter__(self):
                raise AssertionError("delta must read cached costs only")
        fast = Cached([0,0,0])
        fast.add([(0,0), (1,0), (2,0)], 4)
        original = fast.incident[0]
        fast.incident[0] = NoIteration()
        self.assertEqual(fast.delta(0,1), -4)
        fast.incident[0] = original
        fast.check()

    def test_invalid_calls_have_same_validation_and_do_not_mutate_state(self):
        for cls in (Reference, Cached):
            instance = cls([0,1,2])
            for core in ([], [(0,0),(0,1)], [(3,0)], [(0,True)], [(True,0)]):
                with self.subTest(cls=cls.__module__, core=core), self.assertRaises(ValueError):
                    instance.add(core)
            for method, args in (
                ("delta", (0,True)), ("recolor", (0,1,2)),
                ("reset_colors", ([0,1],)), ("reset_colors", ([0,1,3],)),
                ("evaluate", ([0,1],)),
            ):
                with self.subTest(cls=cls.__module__, method=method), self.assertRaises(ValueError):
                    getattr(instance, method)(*args)
            self.assertEqual(instance.colors, [0,1,2])
            self.assertEqual(instance.cores, [])
            instance.check()

    def test_fixed_work_guided_search_is_identical_on_n21_seed5_candidate(self):
        source = ROOT/"results"/"local_holdout01"/"n21_s5_w1000.json"
        grid = json.loads(source.read_text(encoding="utf-8"))["grid"]
        results = []
        for cost_class in (Reference, Cached):
            with patch.object(guided_search, "CoreFeedback", cost_class):
                result = guided_search.run_guided(
                    21, grid, seed=5, mode="feedback", solver_name="g4",
                    epochs=10, epoch_steps=2000, sat_calls=4, conflicts=1000,
                    seconds=120, anchor="top_left",
                )
            self.assertEqual(result["epochs_completed"], 10)
            self.assertEqual(result["steps"], 20_000)
            self.assertGreater(result["unique_cores"], 0)
            self.assertGreater(result["core_guided_moves"]+result["score_changed_moves"], 0)
            results.append(without_timings(result))
        # Includes complete best grid, complete core pool, every SAT outcome,
        # per-call decisions/conflicts, releases and guidance counters.
        self.assertEqual(results[0], results[1])


if __name__ == "__main__":
    unittest.main()
