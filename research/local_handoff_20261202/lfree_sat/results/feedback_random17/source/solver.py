"""Auditable SAT encodings for the directed equal-arm L in the 2025 paper.

Coordinates are zero-based row,column. Only (r,c),(r+d,c),(r+d,c+d)
with d>0 are forbidden. No wrapping or additional orientations are used.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import random
import time

import pysat
from pysat.solvers import Solver


class Encoding:
    def __init__(self, n, k=3, amo=True, symmetry="none", order="row", seed=0):
        if type(n) is not int or n < 1 or type(k) is not int or k < 1:
            raise ValueError("n and k must be positive integers")
        if symmetry not in ("none", "first") or order not in ("row", "degree", "random"):
            raise ValueError("unsupported symmetry or ordering")
        if symmetry == "first" and not amo:
            raise ValueError("first-occurrence implementation requires exactly-one colors")
        self.n, self.k = n, k
        self.triples = [((r, c), (r+d, c), (r+d, c+d))
                        for d in range(1, n)
                        for r in range(n-d) for c in range(n-d)]
        cells = [(r, c) for r in range(n) for c in range(n)]
        degrees = Counter(v for e in self.triples for v in e)
        if order == "degree":
            if seed:
                random.Random(seed).shuffle(cells)
            cells.sort(key=lambda p: -degrees[p])
        elif order == "random":
            random.Random(seed).shuffle(cells)
        self.cells = cells
        self.ids = {p: i for i, p in enumerate(cells)}
        self.nvars = n*n*k
        self.clauses = []
        for r, c in cells:
            xs = [self.var(r, c, color) for color in range(k)]
            self.clauses.append(xs)
            if amo:
                self.clauses.extend([-xs[a], -xs[b]]
                                    for a in range(k) for b in range(a+1, k))
        for triple in self.triples:
            for color in range(k):
                self.clauses.append([-self.var(*p, color) for p in triple])
        if symmetry == "first":
            # seen[i,c] iff color c appears among cells 0..i. Each color c>0
            # must have an earlier occurrence of c-1. Relabel by first use.
            seen = {}
            for i, p in enumerate(cells):
                for color in range(k):
                    self.nvars += 1
                    y = self.nvars
                    seen[i, color] = y
                    x = self.var(*p, color)
                    self.clauses.append([-x, y])
                    if i:
                        previous = seen[i-1, color]
                        self.clauses.extend([[-previous, y], [-y, previous, x]])
                    else:
                        self.clauses.append([-y, x])
                    if color:
                        self.clauses.append([-x, seen[i-1, color-1]] if i else [-x])

    def var(self, r, c, color):
        if not (0 <= color < self.k):
            raise ValueError("color out of range")
        return self.ids[r, c] * self.k + color + 1

    def decode(self, model):
        positive = {x for x in model if x > 0}
        grid = []
        for r in range(self.n):
            row = []
            for c in range(self.n):
                available = [a for a in range(self.k) if self.var(r, c, a) in positive]
                if not available:
                    raise ValueError(f"model omits every color of cell {(r,c)}")
                # Sound also for weak encoding: choosing a subset cannot create
                # a monochromatic forbidden triple absent in all true colors.
                row.append(min(available))
            grid.append(row)
        return grid

    def canonicalize(self, grid):
        names = {}
        result = [row[:] for row in grid]
        for r, c in self.cells:
            a = grid[r][c]
            if a not in names:
                names[a] = len(names)
            result[r][c] = names[a]
        return result

    def phases(self, grid):
        return [self.var(r, c, a) * (1 if grid[r][c] == a else -1)
                for r, c in self.cells for a in range(self.k)]


def run(n, k=3, solver_name="cadical195", amo=True, symmetry="none", order="row",
        seed=0, budget_conflicts=100000, hint=None):
    if type(budget_conflicts) is not int or budget_conflicts <= 0:
        raise ValueError("budget_conflicts must be a positive integer; zero disables backend limits")
    started = time.perf_counter()
    encoding = Encoding(n, k, amo, symmetry, order, seed)
    built = time.perf_counter()
    with Solver(name=solver_name, bootstrap_with=encoding.clauses, use_timer=True) as sat:
        if hint is not None:
            if len(hint) != n or any(len(row) != n for row in hint):
                raise ValueError("phase grid has wrong dimensions")
            if symmetry == "first":
                hint = encoding.canonicalize(hint)
            sat.set_phases(encoding.phases(hint))
        sat.conf_budget(budget_conflicts)
        before = time.perf_counter()
        status = sat.solve_limited()
        solved = time.perf_counter()
        grid = encoding.decode(sat.get_model()) if status is True else None
        statistics = sat.accum_stats()
    return {
        "status": "SAT" if status is True else "SOLVER_UNSAT_UNCERTIFIED" if status is False else "BUDGET",
        "n": n, "k": k, "orientation": "paper-lower-left", "grid": grid,
        "solver": solver_name, "pysat_version": pysat.__version__,
        "amo": amo, "symmetry": symmetry, "order": order, "seed": seed,
        "seed_meaning": "Python cell-order permutation only; backend default is deterministic",
        "budget_conflicts": budget_conflicts, "variables": encoding.nvars,
        "budget_kind": "backend soft conflict limit; external wall limit required",
        "clauses": len(encoding.clauses), "triples": len(encoding.triples),
        "build_seconds": built-started, "solve_seconds": solved-before,
        "total_seconds": time.perf_counter()-started, "stats": statistics,
        "phase_hint": hint is not None,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--weak", action="store_true")
    p.add_argument("--symmetry", choices=["none", "first"], default="none")
    p.add_argument("--order", choices=["row", "degree", "random"], default="row")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--budget-conflicts", type=int, default=100000)
    p.add_argument("--hint", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    hint = json.loads(a.hint.read_text(encoding="utf-8"))["grid"] if a.hint else None
    result = run(a.n, a.k, a.solver, not a.weak, a.symmetry, a.order, a.seed,
                 a.budget_conflicts, hint)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "grid"}))


if __name__ == "__main__":
    main()
