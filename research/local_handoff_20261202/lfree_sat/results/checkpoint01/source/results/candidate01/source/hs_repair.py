"""Implicit hitting-set adaptation for repairing an embedded L-free grid.

This is a problem-specific use of established implicit hitting-set / MaxSAT
ideas, not a new general-purpose SAT algorithm.  PySAT Hitman's ``sorted`` mode
uses RC2 to find a minimum-cardinality set hitting every collected UNSAT core.
The chosen cells may change between rounds, so an unnecessarily released cell
can become frozen again.  Only assumptions freeze source colors; the primary
solver's permanent formula is always the unrestricted grid CNF.

Primary SAT conflict budgets are soft backend limits.  Hitman itself is not
budgeted here, so an outer process must enforce the entire wall-clock limit.
Exhausting a primary solve budget returns BUDGET without inventing an UNSAT
core.  No outcome of this module certifies nonexistence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import time
from pathlib import Path
from typing import Any, Sequence

from pysat.examples.hitman import Hitman
from pysat.solvers import Solver

try:
    from .solver import Encoding
    from .repair import ANCHORS, SUPPORTED_SOLVERS, _check_input, _offset, _write_result
except ImportError:
    from solver import Encoding
    from repair import ANCHORS, SUPPORTED_SOLVERS, _check_input, _offset, _write_result


def run_hs_repair(
    n: int,
    input_grid: Sequence[Sequence[int]],
    seed: int = 0,
    solver_name: str = "cadical195",
    budget_conflicts: int = 20_000,
    rounds: int = 500,
    anchor: str = "random",
    checkpoint_path: str | Path | None = None,
    candidate: bool = False,
) -> dict[str, Any]:
    """Use accumulated cores to minimize the number of currently thawed cells.

    A core C of frozen source-color assumptions proves that every extendable
    choice of frozen source colors must release at least one member of C.
    Hitman computes a minimum-cardinality hitting set H for collected cores,
    and the next SAT call freezes precisely all old cells outside H.  It does
    not force released cells to change color.  The primary solver and Hitman
    instance both persist throughout the run.

    Minimum cardinality is computed for the *collected cores*, rather than an
    exhaustively known family.  Only a returned complete SAT coloring is a
    candidate construction, and the caller must independently verify it.
    """
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")
    if type(rounds) is not int or rounds < 1:
        raise ValueError("rounds must be a positive integer")
    if type(budget_conflicts) is not int or budget_conflicts < 1:
        raise ValueError("budget_conflicts must be a positive integer")
    if solver_name not in SUPPORTED_SOLVERS:
        raise ValueError(f"supported budgeted solvers: {SUPPORTED_SOLVERS}")
    if anchor not in (*ANCHORS, "random"):
        raise ValueError(f"anchor must be one of {(*ANCHORS, 'random')}")

    started = time.perf_counter()
    source = _check_input(input_grid, n, 3, require_lfree=not candidate)
    m = len(source)
    rng = random.Random(seed)
    if anchor == "random":
        anchor = rng.choice(ANCHORS)
    dr, dc = _offset(n, m, anchor)
    enc = Encoding(n, k=3, amo=True, symmetry="none", order="row", seed=seed)
    old_colors = {(r + dr, c + dc): source[r][c] for r in range(m) for c in range(m)}
    literal_cell = {enc.var(r, c, color): (r, c) for (r, c), color in old_colors.items()}
    universe = set(literal_cell)
    phases = []
    for r in range(n):
        for c in range(n):
            preferred = old_colors.get((r, c), rng.randrange(3))
            phases.extend(enc.var(r, c, color) * (1 if color == preferred else -1)
                          for color in range(3))

    result: dict[str, Any] = {
        "method": "implicit_hitting_set_assumption_repair",
        "method_status": "problem adaptation of established implicit hitting-set / MaxSAT ideas",
        "n": n,
        "k": 3,
        "orientation": "paper-lower-left",
        "source_n": m,
        "candidate_input": candidate,
        "source_grid_sha256": hashlib.sha256(json.dumps(source, separators=(",", ":")).encode()).hexdigest(),
        "seed": seed,
        "solver": solver_name,
        "anchor": anchor,
        "offset": [dr, dc],
        "hitting_solver": "g3",
        "hitting_method": "PySAT Hitman sorted / RC2",
        "hitting_objective": "minimum unweighted cardinality over collected cores",
        "hitting_solver_unbudgeted": True,
        "budget_conflicts": budget_conflicts,
        "budget_kind": "primary_backend_soft_conflict_limit_per_call",
        "rounds_requested": rounds,
        "initial_frozen": len(universe),
        "permanent_source_clauses": 0,
        "same_solver_all_rounds": True,
        "same_hitman_all_rounds": True,
        "status": "RUNNING",
        "active_phase": "initialization",
        "grid": None,
        "trace": [],
        "core_count": 0,
        "solve_seconds": 0.0,
        "hitman_seconds": 0.0,
        "nonexistence_certified": False,
        "scope_note": "Collected cores exclude frozen subproblems only. BUDGET adds no core and proves no nonexistence.",
    }
    checkpoint = Path(checkpoint_path) if checkpoint_path is not None else None
    cores: list[set[int]] = []
    previous_hitting_set: set[int] = set()

    def publish() -> None:
        result["elapsed_seconds"] = time.perf_counter() - started
        if checkpoint is not None:
            _write_result(checkpoint, result)

    publish()
    # Hitman has its own independent optimization formula: the hard clauses
    # below are core-hitting requirements, never clauses of the primary grid.
    with Solver(name=solver_name, bootstrap_with=enc.clauses) as solver, \
            Hitman(htype="sorted", solver="g3") as hitman:
        solver.set_phases(phases)
        for round_index in range(1, rounds + 1):
            result["active_phase"] = "minimum_hitting_set"
            result["active_round"] = round_index
            publish()
            hs_started = time.perf_counter()
            raw_hitting_set = hitman.get()
            hs_seconds = time.perf_counter() - hs_started
            result["hitman_seconds"] += hs_seconds
            if raw_hitting_set is None:
                # All collected cores are nonempty subsets of universe.  Taking
                # the entire universe always hits them; None is an API error.
                raise RuntimeError("Hitman failed to return a hitting set of nonempty cores")
            hitting_set = set(raw_hitting_set)
            if not hitting_set <= universe:
                raise RuntimeError("Hitman returned an unknown source-color assumption")
            if any(not hitting_set.intersection(core) for core in cores):
                raise RuntimeError("Hitman result failed a previously collected core")
            frozen = universe - hitting_set
            record: dict[str, Any] = {
                "round": round_index,
                "core_count_before": len(cores),
                "core_count": len(cores),
                "core_size": None,
                "hitting_set_size": len(hitting_set),
                "hitting_set_cells": [list(literal_cell[lit]) for lit in sorted(hitting_set)],
                "frozen_count": len(frozen),
                "newly_unfrozen_count": len(hitting_set - previous_hitting_set),
                "refrozen_count": len(previous_hitting_set - hitting_set),
                "hitman_seconds": hs_seconds,
                "solve_seconds": None,
            }
            previous_hitting_set = hitting_set
            result["remaining_frozen"] = len(frozen)
            result["hitting_set_size"] = len(hitting_set)
            result["active_phase"] = "primary_sat_solve"
            publish()
            before = solver.accum_stats()
            solve_started = time.perf_counter()
            solver.conf_budget(budget_conflicts)
            outcome = solver.solve_limited(assumptions=sorted(frozen))
            solve_seconds = time.perf_counter() - solve_started
            after = solver.accum_stats()
            result["solve_seconds"] += solve_seconds
            record["solve_seconds"] = solve_seconds
            record["stats_delta"] = {key: after[key] - before.get(key, 0) for key in after}
            record["stats_cumulative"] = after

            if outcome is True:
                result["grid"] = enc.decode(solver.get_model())
                result["status"] = "SAT_REQUIRES_INDEPENDENT_VERIFICATION"
                result["changed_source_cells"] = sum(
                    result["grid"][r][c] != color for (r, c), color in old_colors.items()
                )
                record["outcome"] = "SAT"
            elif outcome is None:
                result["status"] = "BUDGET"
                record["outcome"] = "BUDGET_EXHAUSTED"
                record["core_added"] = False
            else:
                raw_core = solver.get_core() or []
                if any(lit not in frozen for lit in raw_core):
                    raise RuntimeError("backend returned a core outside current frozen assumptions")
                core = set(raw_core)
                record["core_size"] = len(core)
                record["core_cells"] = [list(literal_cell[lit]) for lit in sorted(core)]
                if not core:
                    result["status"] = "SOLVER_UNSAT_UNCERTIFIED"
                    record["outcome"] = "SOLVER_UNSAT_UNCERTIFIED"
                    record["core_added"] = False
                else:
                    # A nonempty core contains only frozen assumptions, hence
                    # is disjoint from H and supplies a new required hit.
                    hs_add_started = time.perf_counter()
                    hitman.hit(sorted(core))
                    add_seconds = time.perf_counter() - hs_add_started
                    record["hitman_seconds"] += add_seconds
                    result["hitman_seconds"] += add_seconds
                    cores.append(core)
                    record["core_count"] = len(cores)
                    result["core_count"] = len(cores)
                    record["outcome"] = "FROZEN_UNSAT"
                    record["core_added"] = True

            result["trace"].append(record)
            result["active_phase"] = "between_rounds" if result["status"] == "RUNNING" else "finished"
            result["stats_cumulative"] = after
            publish()
            if result["status"] != "RUNNING":
                break
        else:
            result["status"] = "NO_WITNESS_WITHIN_BUDGET"
            result["active_phase"] = "finished"
            publish()
    publish()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--solver", choices=SUPPORTED_SOLVERS, default="cadical195")
    parser.add_argument("--budget-conflicts", type=int, default=20_000)
    parser.add_argument("--rounds", type=int, default=500)
    parser.add_argument("--anchor", choices=(*ANCHORS, "random"), default="random")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--candidate", action="store_true", help="allow an invalid source as a repair seed, never as a witness")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
    if isinstance(payload, dict):
        if payload.get("orientation", "paper-lower-left") != "paper-lower-left":
            raise ValueError("input must use paper-lower-left orientation")
        if payload.get("k", 3) != 3:
            raise ValueError("this repair experiment expects three colors")
        grid = payload["grid"]
    else:
        grid = payload
    result = run_hs_repair(
        args.n, grid, seed=args.seed, solver_name=args.solver,
        budget_conflicts=args.budget_conflicts, rounds=args.rounds,
        anchor=args.anchor, checkpoint_path=args.output, candidate=args.candidate,
    )
    result["source_file_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    if args.output is not None:
        _write_result(args.output, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
