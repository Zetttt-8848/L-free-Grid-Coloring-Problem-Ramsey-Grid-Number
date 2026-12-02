import random
import unittest
from unittest.mock import patch
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hs_repair import greedy_hitting_set,run_hs_repair
from verifier import check_grid
from solver import run


class StrategiesTests(unittest.TestCase):
    def test_greedy_covers_all_cores_without_redundant_single_hits(self):
        rng=random.Random(9041)
        for _ in range(80):
            cores=[set(rng.sample(range(20),rng.randrange(1,8))) for _ in range(rng.randrange(1,25))]
            hits=greedy_hitting_set(cores)
            self.assertTrue(all(hits&core for core in cores))
            for x in hits:
                self.assertFalse(all((hits-{x})&core for core in cores))
        self.assertEqual(greedy_hitting_set([]),set())

    def test_greedy_repairs_invalid_tiny_candidate(self):
        result=run_hs_repair(2,[[0,1],[0,0]],candidate=True,hitting_mode="greedy",rounds=20)
        self.assertIsNotNone(result["grid"])
        self.assertEqual(check_grid(result["grid"],2,3),[])
        self.assertTrue(any(t["outcome"]=="FROZEN_UNSAT" for t in result["trace"]))

    def test_solver_rejects_disabled_conflict_limits(self):
        for value in (0,-1,True,1.5):
            with self.assertRaises(ValueError):
                run(2,budget_conflicts=value)


if __name__=="__main__":
    unittest.main()
