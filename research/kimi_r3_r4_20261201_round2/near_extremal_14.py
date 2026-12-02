#!/usr/bin/env python3
"""Budgeted T14 parent experiment with proved T13 facet rainbow floors."""

import argparse
import json
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT / "research" / "kimi_r3_r4_20261201"
sys.path.insert(0, str(PREVIOUS))

from r15_experiment import Formula, decode_and_check, need, physical_counts, sha256, triangle

OUT = HERE / "results"
TRANSLATIONS = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def facet_geometry(n):
    """Return the three order-(n-1) facets in literal host coordinates."""
    source_cells, source_ls = triangle(n - 1)
    facets = []
    for translation in TRANSLATIONS:
        a, b, _ = translation
        cells = [(x + a + b, y + b) for x, y in source_cells]
        ls = [tuple(cells[v] for v in corners) for corners in source_ls]
        facets.append({"translation": translation, "cells": cells, "ls": ls})
    return facets


class ParentFormula(Formula):
    def __init__(self, n=14, budget=16, facet_floor=13, branch="bichromatic"):
        super().__init__(n, budget, branch)
        self.facet_floor = facet_floor
        self.l_position = {corners: i for i, corners in enumerate(self.ls)}
        self.facets = []
        self.facet_counters = {}
        for facet in facet_geometry(n):
            q_indices = []
            for corners in facet["ls"]:
                host_corners = tuple(self.index[cell] for cell in corners)
                q_indices.append(self.l_position[host_corners])
            label = "a%d_b%d_c%d" % facet["translation"]
            flags = [self.q[i] for i in q_indices]
            counter = self.add_lower_counter(flags, facet_floor, label)
            self.facets.append({**facet, "label": label, "q_indices": q_indices})

    def add_lower_counter(self, flags, k, label):
        """Require at least k true flags with exact capped prefix counters."""
        n = len(flags)
        need(k >= 0, "negative lower bound")
        if k == 0:
            self.facet_counters[label] = {}
            return {}
        need(n > k, "lower-bound counter is not a proper cap")
        counter = {}
        for j in range(1, k + 1):
            counter[1, j] = self.new_var()
        self.add([-flags[0], counter[1, 1]])
        self.add([-counter[1, 1], flags[0]])
        for j in range(2, k + 1):
            self.add([-counter[1, j]])
        for i in range(2, n + 1):
            x = flags[i - 1]
            for j in range(1, k + 1):
                counter[i, j] = self.new_var()
                cur = counter[i, j]
                prev = counter[i - 1, j]
                self.add([-prev, cur])
                if j == 1:
                    self.add([-x, cur])
                    self.add([-cur, prev, x])
                else:
                    prev_lower = counter[i - 1, j - 1]
                    self.add([-prev_lower, -x, cur])
                    self.add([-cur, prev, prev_lower])
                    self.add([-cur, prev, x])
        self.add([counter[n, k]])
        self.facet_counters[label] = counter
        return counter

    def metadata(self):
        result = super().metadata()
        result["facet_floor"] = self.facet_floor
        result["facets"] = [
            {
                "label": facet["label"],
                "translation": facet["translation"],
                "cells": facet["cells"],
                "directed_Ls": facet["ls"],
                "rainbow_q_indices": facet["q_indices"],
            }
            for facet in self.facets
        ]
        result["facet_counter_variables"] = {
            label: {f"{i},{j}": variable for (i, j), variable in counter.items()}
            for label, counter in self.facet_counters.items()
        }
        return result


def decode_parent(formula, model):
    colors, rainbow_count = decode_and_check(formula, model)
    positive = {lit for lit in model if lit > 0}
    _, rainbows = physical_counts(formula.n, colors)
    rainbow_set = set(rainbows)
    facet_counts = {}
    for facet in formula.facets:
        actual_flags = [int(formula.ls[i] in rainbow_set) for i in facet["q_indices"]]
        facet_counts[facet["label"]] = sum(actual_flags)
        need(sum(actual_flags) >= formula.facet_floor, "model violates a facet floor")
        counter = formula.facet_counters[facet["label"]]
        for (i, j), variable in counter.items():
            expected = int(sum(actual_flags[:i]) >= j)
            need(int(variable in positive) == expected, f"facet counter mismatch at {facet['label']} {(i, j)}")
    return colors, rainbow_count, facet_counts


def solve_case(branch, conflicts, outdir=OUT):
    started = time.monotonic()
    formula = ParentFormula(branch=branch)
    cnf = formula.cnf_bytes()
    outdir.mkdir(parents=True, exist_ok=True)
    stem = f"T14_B16_F13_{branch}"
    cnf_path = outdir / f"{stem}.cnf"
    cnf_path.write_bytes(cnf)
    (outdir / f"{stem}_variables.json").write_text(
        json.dumps(formula.metadata(), indent=2) + "\n", encoding="utf-8"
    )
    result = {
        "n": 14,
        "budget": 16,
        "facet_floor": 13,
        "branch": branch,
        "conflict_budget": conflicts,
        "variables": formula.nv,
        "clauses": len(formula.clauses),
        "directed_L_count": len(formula.ls),
        "facet_L_counts": [len(facet["ls"]) for facet in formula.facets],
        "cnf": cnf_path.name,
        "cnf_sha256": sha256(cnf),
    }
    solver = Cadical195(bootstrap_with=formula.clauses, with_proof=True)
    solver.conf_budget(conflicts)
    outcome = solver.solve_limited()
    result["solver_return"] = {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[outcome]
    result["solver_stats"] = solver.accum_stats()
    if outcome is True:
        colors, rainbow_count, facet_counts = decode_parent(formula, solver.get_model())
        witness = {
            "n": 14,
            "budget": 16,
            "facet_floor": 13,
            "branch": branch,
            "cells": formula.cells,
            "colors": colors,
            "rainbow_count": rainbow_count,
            "facet_rainbow_counts": facet_counts,
            "cnf_sha256": result["cnf_sha256"],
        }
        raw = (json.dumps(witness, indent=2) + "\n").encode("utf-8")
        path = outdir / f"{stem}_witness.json"
        path.write_bytes(raw)
        result.update(
            status="SAT_MODEL_VALIDATED",
            witness=path.name,
            witness_sha256=sha256(raw),
            rainbow_count=rainbow_count,
            facet_rainbow_counts=facet_counts,
        )
    elif outcome is False:
        proof = solver.get_proof()
        raw = ("\n".join(proof) + "\n").encode("ascii")
        path = outdir / f"{stem}.drat"
        path.write_bytes(raw)
        result.update(
            status="UNSAT_PROOF_UNCHECKED",
            proof=path.name,
            proof_sha256=sha256(raw),
            proof_lines=len(proof),
        )
    else:
        result["status"] = "UNDECIDED"
    solver.delete()
    result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conflicts", type=int, default=20000)
    parser.add_argument("--branch", choices=("both", "bichromatic", "rainbow"), default="both")
    parser.add_argument("--outdir", type=Path, default=OUT)
    args = parser.parse_args()
    branches = ("bichromatic", "rainbow") if args.branch == "both" else (args.branch,)
    results = [solve_case(branch, args.conflicts, args.outdir) for branch in branches]
    if any(result["status"] == "SAT_MODEL_VALIDATED" for result in results):
        overall = "SAT_MODEL_VALIDATED"
    elif len(results) == 2 and all(result["status"] == "UNSAT_PROOF_UNCHECKED" for result in results):
        overall = "BOTH_BRANCHES_UNSAT_PROOFS_UNCHECKED"
    else:
        overall = "UNDECIDED"
    result = {
        "status": overall,
        "theorem_claim": "None without independent witness or complete checked UNSAT proofs",
        "branch_coverage": "Extreme L is bichromatic with any repeated-corner position or normalized rainbow",
        "results": results,
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    args.outdir.mkdir(parents=True, exist_ok=True)
    (args.outdir / "run_results.json").write_bytes(raw)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
