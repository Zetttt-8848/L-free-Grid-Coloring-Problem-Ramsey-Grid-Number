"""Small exhaustive correctness checks, not performance benchmarks."""

from __future__ import annotations

import copy
from itertools import combinations, product
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pysat.solvers import Solver

from solver import Encoding
from verifier import ORIENTATION, check_grid, load_witness, validate_witness


def witness(grid, k=3):
    return {
        "schema_version": 1,
        "n": len(grid),
        "k": k,
        "orientation": ORIENTATION,
        "grid": grid,
        "provenance": {},
    }


def fixed_colors(encoding, grid):
    return [
        encoding.var(r, c, color) * (1 if color == grid[r][c] else -1)
        for r in range(encoding.n)
        for c in range(encoding.n)
        for color in range(encoding.k)
    ]


class IndependentVerifierTests(unittest.TestCase):
    def test_paper20_published_witness(self):
        data = load_witness(ROOT / "inputs" / "paper20.json")
        report = validate_witness(data)
        self.assertEqual((data["n"], data["k"]), (20, 3))
        self.assertTrue(report["valid"])
        self.assertEqual(report["checked_pairs"], 2470)
        self.assertEqual(report["violations"], [])

    def test_published_witness_detects_forced_violation(self):
        data = load_witness(ROOT / "inputs" / "paper20.json")
        for r, c in ((0, 0), (1, 0), (1, 1)):
            data["grid"][r][c] = 0
        report = validate_witness(data)
        self.assertFalse(report["valid"])
        self.assertIn(
            {"color": 0, "cells": [[0, 0], [1, 0], [1, 1]]},
            report["violations"],
        )

    def test_orientation_is_directed_without_wrapping(self):
        self.assertEqual(
            check_grid([[0, 1], [0, 0]], 2, 2),
            [{"color": 0, "cells": [[0, 0], [1, 0], [1, 1]]}],
        )
        # Transposition would make a different orientation, not a legal symmetry.
        self.assertEqual(check_grid([[0, 0], [1, 0]], 2, 2), [])
        self.assertEqual(check_grid([[0]], 1, 1), [])

    def test_antidiagonal_reflection_preserves_validity(self):
        for colors in product(range(3), repeat=4):
            grid = [list(colors[:2]), list(colors[2:])]
            reflected = [[grid[1 - c][1 - r] for c in range(2)] for r in range(2)]
            self.assertEqual(bool(check_grid(grid, 2, 3)), bool(check_grid(reflected, 2, 3)))

    def test_strict_dimensions_colors_and_schema(self):
        baseline = witness([[0, 1], [1, 0]])
        bad_changes = [
            ("n", True), ("n", 2.0), ("n", 0), ("n", -1),
            ("k", False), ("k", 3.0), ("k", 0),
            ("schema_version", True), ("schema_version", 1.0),
            ("schema_version", 2), ("orientation", "transpose"),
            ("grid", [[0, 1]]), ("grid", [[0], [1, 0]]),
            ("grid", [[0, 1], [1, True]]),
            ("grid", [[0, 1], [1, 0.0]]),
            ("grid", [[0, 1], [1, -1]]),
            ("grid", [[0, 1], [1, 3]]),
            ("grid", ((0, 1), (1, 0))),
            ("provenance", []), ("provenance", {"x": float("nan")}),
            ("provenance", {"x": float("inf")}),
            ("provenance", {1: "non-string key"}),
        ]
        for key, value in bad_changes:
            with self.subTest(key=key, value=value):
                data = copy.deepcopy(baseline)
                data[key] = value
                with self.assertRaises(ValueError):
                    validate_witness(data)
        with self.assertRaises(ValueError):
            validate_witness([])
        data = copy.deepcopy(baseline)
        del data["provenance"]
        with self.assertRaises(ValueError):
            validate_witness(data)
        data = copy.deepcopy(baseline)
        data["unknown_field"] = 0
        with self.assertRaises(ValueError):
            validate_witness(data)

    def test_strict_json_rejects_duplicate_keys_and_nonfinite_numbers(self):
        valid_text = json.dumps(witness([[0]], k=1))
        invalid_texts = [
            valid_text.replace('"n": 1', '"n": 1, "n": 1'),
            valid_text.replace('"provenance": {}', '"provenance": {"a": 1, "a": 2}'),
            valid_text.replace('"provenance": {}', '"provenance": {"a": NaN}'),
            valid_text.replace('"provenance": {}', '"provenance": {"a": Infinity}'),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "witness.json"
            for text in invalid_texts:
                with self.subTest(text=text):
                    path.write_text(text, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_witness(path)


class EncodingTests(unittest.TestCase):
    def test_geometric_triples_and_count(self):
        for n in range(1, 9):
            enc = Encoding(n)
            expected = set()
            for col in range(n):
                for upper, lower in combinations(range(n), 2):
                    right = col + lower - upper
                    if right < n:
                        expected.add(((upper, col), (lower, col), (lower, right)))
            self.assertEqual(set(enc.triples), expected)
            self.assertEqual(len(enc.triples), len(expected))
            self.assertEqual(len(expected), n * (n - 1) * (2 * n - 1) // 6)

    def test_all_81_colorings_match_strict_and_weak_cnf(self):
        for amo in (False, True):
            for order in ("row", "degree", "random"):
                enc = Encoding(2, k=3, amo=amo, order=order, seed=11)
                valid_count = 0
                with Solver(name="m22", bootstrap_with=enc.clauses) as sat:
                    for colors in product(range(3), repeat=4):
                        grid = [list(colors[:2]), list(colors[2:])]
                        expected = not check_grid(grid, 2, 3)
                        valid_count += expected
                        with self.subTest(amo=amo, order=order, grid=grid):
                            actual = sat.solve(assumptions=fixed_colors(enc, grid))
                            self.assertEqual(actual, expected)
                            if actual:
                                self.assertEqual(enc.decode(sat.get_model()), grid)
                self.assertEqual(valid_count, 72)

    def test_all_nonempty_multicolor_assignments_decode_safely(self):
        enc = Encoding(2, k=3, amo=False)
        subsets = [tuple(c for c in range(3) if mask & (1 << c)) for mask in range(1, 8)]
        satisfying = 0
        for cell_subsets in product(subsets, repeat=4):
            positives = {
                enc.var(index // 2, index % 2, color)
                for index, subset in enumerate(cell_subsets)
                for color in subset
            }
            satisfied = all(
                any((literal in positives) if literal > 0 else (-literal not in positives)
                    for literal in clause)
                for clause in enc.clauses
            )
            if not satisfied:
                continue
            satisfying += 1
            grid = enc.decode(list(positives))
            self.assertEqual(check_grid(grid, 2, 3), [])
            # Verify the stronger subset argument for every possible chosen color.
            for choices in product(*cell_subsets):
                chosen = [list(choices[:2]), list(choices[2:])]
                self.assertEqual(check_grid(chosen, 2, 3), [])
        self.assertGreater(satisfying, 72)  # Real multicolor models were exercised.

    def test_first_occurrence_preserves_every_coloring_orbit(self):
        for order in ("row", "degree", "random"):
            enc = Encoding(2, k=3, amo=True, symmetry="first", order=order, seed=11)
            with Solver(name="m22", bootstrap_with=enc.clauses) as sat:
                for colors in product(range(3), repeat=4):
                    grid = [list(colors[:2]), list(colors[2:])]
                    # Independent canonicalization in the encoder's exposed cell order.
                    names = {}
                    canonical = [[-1] * 2 for _ in range(2)]
                    for r, c in enc.cells:
                        names.setdefault(grid[r][c], len(names))
                        canonical[r][c] = names[grid[r][c]]
                    self.assertEqual(enc.canonicalize(grid), canonical)
                    expected = not check_grid(grid, 2, 3)
                    self.assertEqual(sat.solve(assumptions=fixed_colors(enc, canonical)), expected)
                    is_canonical = grid == canonical
                    self.assertEqual(
                        sat.solve(assumptions=fixed_colors(enc, grid)), expected and is_canonical
                    )

    def test_variable_permutation_is_bijective(self):
        for order in ("row", "degree", "random"):
            enc = Encoding(5, k=3, order=order, seed=11)
            identifiers = [enc.var(r, c, a) for r in range(5) for c in range(5) for a in range(3)]
            self.assertEqual(sorted(identifiers), list(range(1, 76)))

    def test_one_color_small_boundary(self):
        for amo in (False, True):
            for n, expected in ((1, True), (2, False)):
                enc = Encoding(n, k=1, amo=amo)
                with Solver(name="m22", bootstrap_with=enc.clauses) as sat:
                    self.assertEqual(sat.solve(), expected)

    def test_decoder_rejects_omitted_cell(self):
        enc = Encoding(2)
        with self.assertRaises(ValueError):
            enc.decode([])


if __name__ == "__main__":
    unittest.main()
