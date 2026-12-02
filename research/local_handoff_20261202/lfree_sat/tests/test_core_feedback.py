import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core_feedback import CoreFeedback


def independent_cost(colors, cores, weights):
    """Full reference deliberately uses no class cache or evaluate method."""
    return sum(weight for core, weight in zip(cores, weights)
               if all(colors[cell] == color for cell, color in core))


class CoreFeedbackTests(unittest.TestCase):
    def assert_moves_correct(self, feedback):
        baseline = independent_cost(feedback.colors, feedback.cores, feedback.weights)
        self.assertEqual(feedback.weighted_violations, baseline)
        self.assertEqual(feedback.evaluate(), baseline)
        for cell, old in enumerate(feedback.colors):
            for new in range(3):
                modified = feedback.colors[:]
                modified[cell] = new
                self.assertEqual(feedback.delta(cell, new),
                                 independent_cost(modified, feedback.cores, feedback.weights) - baseline)
        feedback.check()

    def test_zero_one_two_mismatch_transitions_and_long_core(self):
        feedback = CoreFeedback([0] * 17)
        feedback.add([(cell, 0) for cell in range(17)], weight=5)
        for cell, old, new, mismatch, objective in [
            (0, 0, 1, 1, 0), (1, 0, 2, 2, 0), (0, 1, 2, 2, 0),
            (1, 2, 0, 1, 0), (0, 2, 0, 0, 5), (0, 0, 0, 0, 5)
        ]:
            self.assert_moves_correct(feedback)
            feedback.recolor(cell, old, new)
            self.assertEqual(feedback.mismatches, [mismatch])
            self.assertEqual(feedback.weighted_violations, objective)
        self.assert_moves_correct(feedback)

    def test_core_canonicalization_and_weight_cap(self):
        feedback = CoreFeedback([0, 1, 2], weight=3, max_weight=5)
        self.assertTrue(feedback.add([(2, 2), (0, 0), (2, 2)]))
        self.assertEqual(feedback.cores, [((0, 0), (2, 2))])
        self.assertEqual(feedback.weights, [3])
        self.assertTrue(feedback.add([(0, 0), (2, 2)], weight=10))
        self.assertEqual(feedback.weights, [5])
        self.assertFalse(feedback.add([(2, 2), (0, 0)]))
        self.assert_moves_correct(feedback)

    def test_capacity_drops_only_new_cores_and_preserves_old_weights(self):
        feedback = CoreFeedback([0, 1], max_cores=1)
        self.assertTrue(feedback.add([(0, 0)], weight=1))
        self.assertFalse(feedback.add([(1, 1)], weight=9))
        self.assertTrue(feedback.add([(0, 0)], weight=3))
        self.assertEqual(feedback.weights, [4])
        self.assert_moves_correct(feedback)
        disabled = CoreFeedback([0], max_cores=0)
        self.assertFalse(disabled.add([(0, 0)]))
        self.assertEqual(disabled.cores, [])
        self.assert_moves_correct(disabled)

    def test_fixed_labels_do_not_merge_color_permutations(self):
        feedback = CoreFeedback([0, 1])
        feedback.add([(0, 0), (1, 1)], weight=2)
        feedback.add([(0, 1), (1, 0)], weight=3)
        self.assertEqual(len(feedback.cores), 2)
        self.assertEqual(feedback.evaluate(), 2)
        self.assertEqual(feedback.evaluate([1, 0]), 3)
        self.assertEqual(feedback.evaluate([2, 1]), 0)

    def test_external_colors_are_copied_and_reset_keeps_cores(self):
        original = [0, 1, 2]
        feedback = CoreFeedback(original)
        original[0] = 1
        self.assertEqual(feedback.colors, [0, 1, 2])
        feedback.add([(0, 0)], weight=2)
        replacement = [2, 1, 2]
        feedback.reset_colors(replacement)
        replacement[0] = 0
        self.assertEqual(feedback.colors, [2, 1, 2])
        self.assertEqual(len(feedback.cores), 1)
        self.assert_moves_correct(feedback)

    def test_candidate_moves_break_sampled_core_and_are_reproducible(self):
        feedback = CoreFeedback([0, 1, 2, 0])
        self.assertEqual(feedback.candidate_moves(random.Random(3)), [])
        feedback.add([(0, 0), (1, 1), (2, 2)])
        moves = feedback.candidate_moves(random.Random(3))
        self.assertEqual(moves, feedback.candidate_moves(random.Random(3)))
        self.assertEqual(len(moves), 6)
        for cell, color in moves:
            modified = feedback.colors[:]
            modified[cell] = color
            self.assertEqual(feedback.evaluate(modified), 0)

    def test_validation_rejects_conflicting_assignments_and_stale_state(self):
        feedback = CoreFeedback([0, 1, 2], max_cores=0)
        for core in ([], [(0, 0), (0, 1)], [(3, 0)], [(-1, 0)], [(0, 3)],
                     [(0, True)], [(True, 0)], [(0,)], [None]):
            with self.subTest(core=core), self.assertRaises(ValueError):
                feedback.add(core)
        for weight in (0, -1, True, 0.1):
            with self.assertRaises(ValueError):
                feedback.add([(0, 0)], weight=weight)
        for colors in ([0, 1], [0, 1, 3], [0, 1, True]):
            with self.assertRaises(ValueError):
                feedback.reset_colors(colors)
        with self.assertRaises(ValueError):
            feedback.recolor(0, 1, 2)
        for cell, color in ((3, 0), (-1, 0), (True, 0), (0, True), (0, 3)):
            with self.assertRaises(ValueError):
                feedback.delta(cell, color)
        self.assertEqual(feedback.colors, [0, 1, 2])
        self.assertEqual(feedback.cores, [])

    def test_constructor_validation(self):
        for kwargs in ({"max_cores": -1}, {"max_cores": True},
                       {"max_weight": 0}, {"max_weight": 1.5},
                       {"weight": 0}, {"weight": True}):
            with self.assertRaises(ValueError):
                CoreFeedback([0], **kwargs)
        for colors in ([3], [True], [-1], [1.5]):
            with self.assertRaises(ValueError):
                CoreFeedback(colors)

    def test_randomized_add_recolor_and_reset_against_independent_objective(self):
        rng = random.Random(917124)
        feedback = CoreFeedback([rng.randrange(3) for _ in range(23)],
                                max_cores=40, max_weight=7)
        for step in range(240):
            if step % 19 == 0:
                feedback.reset_colors([rng.randrange(3) for _ in feedback.colors])
            if step % 3 == 0:
                if feedback.cores and rng.random() < 0.4:
                    core = list(rng.choice(feedback.cores))
                    rng.shuffle(core)
                else:
                    cells = rng.sample(range(len(feedback.colors)), rng.randrange(1, 24))
                    core = [(cell, feedback.colors[cell] if rng.random() < 0.9 else rng.randrange(3))
                            for cell in cells]
                feedback.add(core, weight=rng.randrange(1, 10))
            cell = rng.randrange(len(feedback.colors))
            new = rng.randrange(3)
            before = independent_cost(feedback.colors, feedback.cores, feedback.weights)
            delta = feedback.delta(cell, new)
            feedback.recolor(cell, feedback.colors[cell], new)
            after = independent_cost(feedback.colors, feedback.cores, feedback.weights)
            self.assertEqual(after - before, delta)
            self.assert_moves_correct(feedback)


if __name__ == "__main__":
    unittest.main()
