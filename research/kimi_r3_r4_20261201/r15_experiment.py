#!/usr/bin/env python3
"""Budgeted, proof-producing experiment for the order-15 rainbow target.

The solver driver uses python-sat/CaDiCaL. A SAT model is validated against the
physical definition before it is written. An UNSAT result is deliberately
labelled as having an unchecked proof until a separate DRAT check succeeds.
"""

import argparse
import hashlib
import itertools
import json
import time
from pathlib import Path

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
OUT = HERE / "r15_results"


def triangle(n):
    cells = [(x, y) for x in range(1, n) for y in range(x)]
    index = {cell: i for i, cell in enumerate(cells)}
    ls = []
    for x, y in cells:
        for d in range(1, n - x):
            ls.append(tuple(index[p] for p in ((x, y), (x + d, y), (x + d, y + d))))
    return cells, ls


class Formula:
    def __init__(self, n, budget, branch):
        self.n = n
        self.budget = budget
        self.branch = branch
        self.cells, self.ls = triangle(n)
        self.index = {cell: i for i, cell in enumerate(self.cells)}
        self.clauses = []
        self.nv = 0
        self.color = [[self.new_var() for _ in range(3)] for _ in self.cells]
        self.add_color_constraints()
        self.q = [self.new_var() for _ in self.ls]
        for corners, q in zip(self.ls, self.q):
            self.add_rainbow_semantics(corners, q)
        self.extreme = tuple(self.index[p] for p in ((1, 0), (n - 1, 0), (n - 1, n - 2)))
        self.add_extreme_branch()
        self.counter = {}
        self.add_full_counter(self.q, budget)

    def add_color_constraints(self):
        for colors in self.color:
            self.add(colors)
            self.clauses.extend([[-a, -b] for a, b in itertools.combinations(colors, 2)])

    def add_rainbow_semantics(self, corners, q):
        for c in range(3):
            self.add([-self.color[v][c] for v in corners])
        for a, b in itertools.combinations(corners, 2):
            for c in range(3):
                self.add([-q, -self.color[a][c], -self.color[b][c]])
        # With exactly one color per cell, the matching permutation clause
        # reduces to [q] for each rainbow word. Thus q is bidirectional.
        for perm in itertools.permutations(range(3)):
            self.add([q] + [-self.color[v][c] for v, c in zip(corners, perm)])

    def add_extreme_branch(self):
        if self.branch == "none":
            return
        if self.branch == "bichromatic":
            # Palette normalization maps the two colors on E to 0 and 1 but
            # cannot choose which pair of corners is equal. Keep all 3 patterns.
            for v in self.extreme:
                self.add([-self.color[v][2]])
            for c in (0, 1):
                self.add([self.color[v][c] for v in self.extreme])
        else:
            for v, c in zip(self.extreme, (0, 1, 2)):
                self.add([self.color[v][c]])

    def new_var(self):
        self.nv += 1
        return self.nv

    def add(self, clause):
        self.clauses.append(list(clause))

    def add_full_counter(self, flags, k):
        """s[i,j] iff at least j of flags[:i] are true, capped at k."""
        n = len(flags)
        if k < 0:
            self.add([])
            return
        if k == 0:
            for x in flags:
                self.add([-x])
            return
        need(n > k, "cardinality bound is vacuous")
        for j in range(1, k + 1):
            self.counter[1, j] = self.new_var()
        self.add([-flags[0], self.counter[1, 1]])
        self.add([-self.counter[1, 1], flags[0]])
        for j in range(2, k + 1):
            self.add([-self.counter[1, j]])
        for i in range(2, n + 1):
            x = flags[i - 1]
            for j in range(1, k + 1):
                self.counter[i, j] = self.new_var()
                cur = self.counter[i, j]
                prev = self.counter[i - 1, j]
                self.add([-prev, cur])
                if j == 1:
                    self.add([-x, cur])
                    self.add([-cur, prev, x])
                else:
                    prev_lower = self.counter[i - 1, j - 1]
                    self.add([-prev_lower, -x, cur])
                    self.add([-cur, prev, prev_lower])
                    self.add([-cur, prev, x])
            self.add([-self.counter[i - 1, k], -x])

    def cnf_bytes(self):
        lines = [f"p cnf {self.nv} {len(self.clauses)}\n"]
        lines.extend(" ".join(map(str, clause)) + " 0\n" for clause in self.clauses)
        return "".join(lines).encode("ascii")

    def metadata(self):
        return {
            "n": self.n,
            "budget": self.budget,
            "branch": self.branch,
            "cells": self.cells,
            "directed_Ls": self.ls,
            "color_variables": self.color,
            "rainbow_variables": self.q,
            "extreme_cells": self.extreme,
            "counter_variables": {f"{i},{j}": v for (i, j), v in self.counter.items()},
            "variables": self.nv,
            "clauses": len(self.clauses),
        }


def need(condition, message):
    if not condition:
        raise ValueError(message)


def physical_counts(n, colors):
    cells, ls = triangle(n)
    need(len(colors) == len(cells), "wrong color-word length")
    need(all(c in (0, 1, 2) for c in colors), "non-ternary color")
    proper = True
    rainbows = []
    for corners in ls:
        word = [colors[v] for v in corners]
        if word[0] == word[1] == word[2]:
            proper = False
        if len(set(word)) == 3:
            rainbows.append(corners)
    return proper, rainbows


def decode_and_check(formula, model):
    positive = {lit for lit in model if lit > 0}
    colors = []
    for variables in formula.color:
        selected = [c for c in range(3) if variables[c] in positive]
        need(len(selected) == 1, "model does not assign exactly one color")
        colors.append(selected[0])
    proper, rainbows = physical_counts(formula.n, colors)
    need(proper, "model contains a monochromatic L")
    need(len(rainbows) <= formula.budget, "model exceeds rainbow budget")
    actual_q = [int(corners in rainbows) for corners in formula.ls]
    model_q = [int(q in positive) for q in formula.q]
    need(actual_q == model_q, "rainbow indicator semantics mismatch")
    for (i, j), variable in formula.counter.items():
        expected = int(sum(model_q[:i]) >= j)
        need(int(variable in positive) == expected, f"counter mismatch at {(i, j)}")
    extreme_word = tuple(colors[v] for v in formula.extreme)
    if formula.branch == "bichromatic":
        need(set(extreme_word) == {0, 1}, "bichromatic branch normalization mismatch")
    elif formula.branch == "rainbow":
        need(extreme_word == (0, 1, 2), "rainbow branch normalization mismatch")
    elif formula.branch != "none":
        raise ValueError(f"unknown branch: {formula.branch}")
    return colors, len(rainbows)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def solve_case(n, budget, branch, conflicts, outdir=OUT, with_proof=True):
    started = time.monotonic()
    formula = Formula(n, budget, branch)
    cnf = formula.cnf_bytes()
    outdir.mkdir(parents=True, exist_ok=True)
    stem = f"T{n}_B{budget}_{branch}"
    cnf_path = outdir / f"{stem}.cnf"
    cnf_path.write_bytes(cnf)
    (outdir / f"{stem}_variables.json").write_text(
        json.dumps(formula.metadata(), indent=2) + "\n", encoding="utf-8"
    )
    result = {
        "n": n,
        "budget": budget,
        "branch": branch,
        "conflict_budget": conflicts,
        "variables": formula.nv,
        "clauses": len(formula.clauses),
        "directed_L_count": len(formula.ls),
        "cnf": cnf_path.name,
        "cnf_sha256": sha256(cnf),
    }
    solver = Cadical195(bootstrap_with=formula.clauses, with_proof=with_proof)
    solver.conf_budget(conflicts)
    outcome = solver.solve_limited()
    result["solver_return"] = {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[outcome]
    result["solver_stats"] = solver.accum_stats()
    if outcome is True:
        colors, rainbow_count = decode_and_check(formula, solver.get_model())
        witness = {
            "n": n,
            "budget": budget,
            "branch": branch,
            "cells": formula.cells,
            "colors": colors,
            "rainbow_count": rainbow_count,
            "cnf_sha256": result["cnf_sha256"],
        }
        raw = (json.dumps(witness, indent=2) + "\n").encode("utf-8")
        path = outdir / f"{stem}_witness.json"
        path.write_bytes(raw)
        result.update(status="SAT_MODEL_VALIDATED", witness=path.name, witness_sha256=sha256(raw), rainbow_count=rainbow_count)
    elif outcome is False and with_proof:
        proof = solver.get_proof()
        raw = ("\n".join(proof) + "\n").encode("ascii")
        path = outdir / f"{stem}.drat"
        path.write_bytes(raw)
        result.update(status="UNSAT_PROOF_UNCHECKED", proof=path.name, proof_sha256=sha256(raw), proof_lines=len(proof))
    elif outcome is False:
        result["status"] = "UNSAT_BARE_REGRESSION"
    else:
        result["status"] = "UNDECIDED"
    solver.delete()
    result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    return result


def brute_minimum(n):
    cells, ls = triangle(n)
    best = None
    proper_count = 0
    for colors in itertools.product(range(3), repeat=len(cells)):
        proper = True
        value = 0
        for a, b, c in ls:
            ca, cb, cc = colors[a], colors[b], colors[c]
            if ca == cb == cc:
                proper = False
                break
            if ca != cb and cb != cc and ca != cc:
                value += 1
        if not proper:
            continue
        proper_count += 1
        if best is None or value < best:
            best = value
    need(best is not None, f"no proper coloring at order {n}")
    return best, proper_count


def regression(outdir=OUT):
    records = []
    for n in (4, 5, 6):
        minimum, proper_count = brute_minimum(n)
        for budget in (minimum - 1, minimum):
            cases = [solve_case(n, budget, branch, 5000, outdir, with_proof=False) for branch in ("bichromatic", "rainbow")]
            sat = any(case["solver_return"] == "SAT" for case in cases)
            expected = budget >= minimum
            need(sat == expected, f"regression mismatch at n={n}, budget={budget}")
            if not expected:
                need(all(case["solver_return"] == "UNSAT" for case in cases), "incomplete UNSAT regression branches")
            records.append({"n": n, "brute_minimum": minimum, "proper_colorings_enumerated": proper_count, "budget": budget, "expected_any_SAT": expected, "observed_any_SAT": sat, "branches": [{"branch": c["branch"], "return": c["solver_return"]} for c in cases]})
    positive_cases = [solve_case(4, budget, "rainbow", 5000, outdir, with_proof=False) for budget in (0, 1)]
    need(positive_cases[0]["solver_return"] == "UNSAT", "zero-budget positive control must be UNSAT")
    need(positive_cases[1]["solver_return"] == "SAT", "one-budget positive control must be SAT")
    need(positive_cases[1]["rainbow_count"] == 1, "positive control must have exactly one rainbow")
    result = {
        "status": "PASS",
        "scope": "Small-order encoder regression; not an order-15 proof",
        "records": records,
        "positive_budget_cases": positive_cases,
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "regression_results.json").write_bytes(raw)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regression", action="store_true")
    parser.add_argument("--n", type=int, default=15)
    parser.add_argument("--budget", type=int, default=16)
    parser.add_argument("--conflicts", type=int, default=20000)
    parser.add_argument("--branch", choices=("both", "bichromatic", "rainbow", "none"), default="both")
    parser.add_argument("--outdir", type=Path, default=OUT)
    args = parser.parse_args()
    if args.regression:
        regression(args.outdir)
        return
    branches = ("bichromatic", "rainbow") if args.branch == "both" else (args.branch,)
    results = [solve_case(args.n, args.budget, branch, args.conflicts, args.outdir) for branch in branches]
    if any(r["status"] == "SAT_MODEL_VALIDATED" for r in results):
        overall = "SAT_MODEL_VALIDATED"
    elif len(results) == 2 and all(r["status"] == "UNSAT_PROOF_UNCHECKED" for r in results):
        overall = "BOTH_BRANCHES_UNSAT_PROOFS_UNCHECKED"
    else:
        overall = "UNDECIDED"
    result = {
        "status": overall,
        "theorem_claim": "None; unchecked UNSAT proofs do not establish r_15 >= 17",
        "branch_coverage": "Extreme L is bichromatic or rainbow after palette permutation",
        "results": results,
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (args.outdir / "run_results.json").write_bytes(raw)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
