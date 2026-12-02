"""Incremental assumption-only repair of an embedded L-free coloring.

Every solver call uses the same unrestricted grid CNF.  Colors in a translated
copy of the input are temporary assumptions, never permanent clauses.  An
unsatisfiable core therefore excludes only the current frozen extension.

Run with ``python repair.py --n 21 --input inputs/paper20.json --output run.json``.
Conflict budgets apply to individual calls and are backend soft limits: actual
conflicts can overshoot.  A parent process must impose any wall-clock limit, as
solver interrupt support differs among PySAT backends.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import math
import random
import time
from pathlib import Path
from typing import Any, Sequence

from pysat.solvers import Solver

try:
    from .solver import Encoding
except ImportError:
    from solver import Encoding


ANCHORS = ("top_left", "top_right", "bottom_left", "bottom_right")
SUPPORTED_SOLVERS = ("g4", "glucose4", "cadical195")


def _check_input(grid: Sequence[Sequence[int]], n: int, k: int,
                 require_lfree: bool = True) -> list[list[int]]:
    """Reject malformed or non-L-free source grids before freezing them."""
    copied = [list(row) for row in grid]
    m = len(copied)
    if m == 0 or any(len(row) != m for row in copied):
        raise ValueError("input_grid must be a nonempty square grid")
    if m > n:
        raise ValueError("source grid is larger than the requested grid")
    if any(type(color) is not int or not 0 <= color < k for row in copied for color in row):
        raise ValueError(f"source colors must be integer labels in range(0, {k})")
    if not require_lfree:
        return copied
    for r in range(m):
        for c in range(m):
            for d in range(1, min(m - r, m - c)):
                if copied[r][c] == copied[r + d][c] == copied[r + d][c + d]:
                    raise ValueError(f"source has a monochromatic L at {(r, c, d)}")
    return copied


def _source_violations(grid: list[list[int]]) -> int:
    m = len(grid)
    return sum(
        grid[r][c] == grid[r + d][c] == grid[r + d][c + d]
        for r in range(m) for c in range(m)
        for d in range(1, min(m - r, m - c))
    )


def _offset(n: int, m: int, anchor: str) -> tuple[int, int]:
    gap = n - m
    return (gap if anchor.startswith("bottom") else 0,
            gap if anchor.endswith("right") else 0)


def _write_result(path: Path, result: dict[str, Any]) -> None:
    """Keep the latest complete round readable if a parent kills a later call."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _blocked_scores(triples, frozen, literal_cell, old_colors):
    """Score assumptions by the currently supported color bans they can remove.

    Two frozen, equally colored vertices of an L ban their color at its free
    third vertex. Multiple supporting pairs can independently impose the same
    ban. A single relaxed literal removes that ban only if it meets *every*
    supporting pair. The primary score counts such releases, weighted by the
    number of distinct banned colors at the free cell. The secondary score
    credits the fraction of its supporting pairs removed, with the same weight.
    These are selection heuristics only: they add no solver constraints.
    """
    cell_literal = {literal_cell[lit]: lit for lit in frozen}
    supports = defaultdict(set)
    banned_colors = defaultdict(set)
    for triple in triples:
        fixed = [cell for cell in triple if cell in cell_literal]
        if len(fixed) != 2:
            continue
        first, second = fixed
        if old_colors[first] != old_colors[second]:
            continue
        free_cell = next(cell for cell in triple if cell not in cell_literal)
        color = old_colors[first]
        supports[free_cell, color].add(frozenset((cell_literal[first], cell_literal[second])))
        banned_colors[free_cell].add(color)
    scores = {lit: [0, Fraction(0)] for lit in frozen}
    for (cell, _color), pairs in supports.items():
        weight = len(banned_colors[cell])
        common = set.intersection(*(set(pair) for pair in pairs))
        for lit in common:
            scores[lit][0] += weight
        share = Fraction(weight, len(pairs))
        for pair in pairs:
            for lit in pair:
                scores[lit][1] += share
    return {lit: tuple(score) for lit, score in scores.items()}


def run_repair(
    n: int,
    input_grid: Sequence[Sequence[int]],
    *,
    seed: int = 0,
    solver_name: str = "g4",
    budget_conflicts: int = 20_000,
    rounds: int = 30,
    policy: str = "structural",
    anchor: str = "random",
    core_fraction: float = 0.15,
    timeout_fraction: float = 0.04,
    checkpoint_path: str | Path | None = None,
    source_file_sha256: str | None = None,
    candidate: bool = False,
) -> dict[str, Any]:
    """Search for an extension while monotonically relaxing frozen old cells.

    ``structural`` removes cells with many core appearances and many constraints
    that cross the original grid boundary.  ``random`` selects the same number
    of cells uniformly from the same candidate pool.  For an UNSAT call that
    pool is its assumption core; for an exhausted budget it is all frozen cells.
    The relaxation fractions, initial placement, and conflict budget should be
    held fixed when comparing policies.

    ``blocked`` instead ranks the currently supported color bans at free cells.
    It first favors assumptions whose removal eliminates a ban outright, then
    partial support removal. Both scores weight cells by their distinct banned
    color count. The same candidate pool and relaxation counts are retained.

    ``candidate=True`` accepts a grid that may contain monochromatic Ls as
    repair input. The full target CNF remains unchanged, so such input is never
    a witness and all returned SAT grids still require independent verification.

    No outcome from this routine is a certified nonexistence result.  A SAT grid
    is returned for the caller to check independently.  A core proves only the
    frozen subproblem is impossible, and timeout never implies UNSAT.
    """
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")
    if type(rounds) is not int or rounds < 1:
        raise ValueError("rounds must be a positive integer")
    if type(budget_conflicts) is not int or budget_conflicts < 1:
        raise ValueError("budget_conflicts must be a positive integer")
    if type(candidate) is not bool:
        raise ValueError("candidate must be a boolean")
    if policy not in ("random", "structural", "blocked"):
        raise ValueError("policy must be 'random', 'structural', or 'blocked'")
    if anchor not in (*ANCHORS, "random"):
        raise ValueError(f"anchor must be one of {(*ANCHORS, 'random')}")
    if solver_name not in SUPPORTED_SOLVERS:
        raise ValueError(f"supported budgeted solvers: {SUPPORTED_SOLVERS}")
    if not 0 < core_fraction <= 1 or not 0 < timeout_fraction <= 1:
        raise ValueError("relaxation fractions must lie in (0, 1]")

    started = time.perf_counter()
    source = _check_input(input_grid, n, 3, require_lfree=not candidate)
    m = len(source)
    # Separate streams ensure policy tie-breaks cannot alter the initial phases.
    setup_rng = random.Random(seed)
    relax_rng = random.Random(seed ^ 0x5A17)
    if anchor == "random":
        anchor = setup_rng.choice(ANCHORS)
    dr, dc = _offset(n, m, anchor)
    enc = Encoding(n, k=3, amo=True, symmetry="none", order="row", seed=seed)
    old_colors = {(r + dr, c + dc): source[r][c] for r in range(m) for c in range(m)}
    literal_cell = {enc.var(r, c, color): (r, c) for (r, c), color in old_colors.items()}
    frozen = set(literal_cell)
    core_hits = {literal: 0 for literal in frozen}
    boundary_constraints = {cell: 0 for cell in old_colors}
    for triple in enc.triples:
        if any(cell not in old_colors for cell in triple):
            for cell in triple:
                if cell in old_colors:
                    boundary_constraints[cell] += 1
    # Distance is to the newly added region, not all four outside board edges.
    added_sides = []
    if dr:
        added_sides.append(lambda r, c: r - dr + 1)
    if dr + m < n:
        added_sides.append(lambda r, c: dr + m - r)
    if dc:
        added_sides.append(lambda r, c: c - dc + 1)
    if dc + m < n:
        added_sides.append(lambda r, c: dc + m - c)
    distances = {
        cell: min((side(*cell) for side in added_sides), default=n)
        for cell in old_colors
    }

    phases = []
    for r in range(n):
        for c in range(n):
            preferred = old_colors.get((r, c), setup_rng.randrange(3))
            phases.extend(enc.var(r, c, color) * (1 if color == preferred else -1)
                          for color in range(3))

    result: dict[str, Any] = {
        "method": "core_guided_assumption_repair",
        "n": n,
        "k": 3,
        "orientation": "paper-lower-left",
        "source_n": m,
        "candidate_input": candidate,
        "initial_source_violations": _source_violations(source) if candidate else 0,
        "source_grid_sha256": hashlib.sha256(
            json.dumps(source, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
        ).hexdigest(),
        "source_grid_hash_format": "UTF-8 compact JSON array, no whitespace or final newline",
        "source_file_sha256": source_file_sha256,
        "seed": seed,
        "solver": solver_name,
        "policy": policy,
        "anchor": anchor,
        "offset": [dr, dc],
        "budget_conflicts": budget_conflicts,
        "budget_kind": "backend_soft_conflict_limit_per_call",
        "rounds_requested": rounds,
        "core_fraction": core_fraction,
        "timeout_fraction": timeout_fraction,
        "initial_frozen": len(frozen),
        "permanent_source_clauses": 0,
        "same_solver_all_rounds": True,
        "status": "RUNNING",
        "grid": None,
        "trace": [],
        "nonexistence_certified": False,
        "scope_note": "UNSAT with assumptions concerns only that frozen subproblem; budgets do not establish nonexistence.",
    }
    checkpoint = Path(checkpoint_path) if checkpoint_path is not None else None

    def publish() -> None:
        result["elapsed_seconds"] = time.perf_counter() - started
        result["remaining_frozen"] = len(frozen)
        if checkpoint is not None:
            _write_result(checkpoint, result)

    def choose(pool: list[int], count: int) -> list[int]:
        if policy == "random":
            return relax_rng.sample(sorted(pool), count)
        if policy == "blocked":
            scores = _blocked_scores(enc.triples, frozen, literal_cell, old_colors)
            ties = {literal: relax_rng.random() for literal in sorted(pool)}
            return sorted(pool, key=lambda literal: (
                *scores[literal], core_hits[literal], ties[literal]
            ), reverse=True)[:count]
        # Random keys break equal structural scores reproducibly without giving
        # row order an artificial preference.  Core frequency is a heuristic,
        # not an inferred mathematical property of a cell.
        ties = {literal: relax_rng.random() for literal in sorted(pool)}
        return sorted(pool, key=lambda literal: (
            core_hits[literal],
            boundary_constraints[literal_cell[literal]],
            -distances[literal_cell[literal]],
            ties[literal],
        ), reverse=True)[:count]

    publish()
    with Solver(name=solver_name, bootstrap_with=enc.clauses) as solver:
        solver.set_phases(phases)
        for round_index in range(1, rounds + 1):
            assumptions = sorted(frozen)
            before = solver.accum_stats()
            round_started = time.perf_counter()
            solver.conf_budget(budget_conflicts)
            outcome = solver.solve_limited(assumptions=assumptions)
            after = solver.accum_stats()
            record: dict[str, Any] = {
                "round": round_index,
                "frozen_before": len(assumptions),
                "outcome": "SAT" if outcome is True else "FROZEN_UNSAT" if outcome is False and assumptions else "SOLVER_UNSAT_UNCERTIFIED" if outcome is False else "BUDGET_EXHAUSTED",
                "core_size": None,
                "relaxed_count": 0,
                "relaxed_cells": [],
                "elapsed_seconds": time.perf_counter() - round_started,
                "stats_delta": {key: after[key] - before.get(key, 0) for key in after},
                "stats_cumulative": after,
            }
            if outcome is True:
                result["grid"] = enc.decode(solver.get_model())
                result["status"] = "SAT_REQUIRES_INDEPENDENT_VERIFICATION"
                record["frozen_after"] = len(frozen)
                result["trace"].append(record)
                publish()
                break

            if outcome is False:
                raw_core = solver.get_core() or []
                # Guard against an unexpected backend representation rather
                # than silently deleting assumptions not actually in its core.
                if any(literal not in frozen for literal in raw_core):
                    raise RuntimeError("backend returned a core outside the current assumptions")
                pool = sorted(set(raw_core))
                record["core_size"] = len(pool)
                record["core_cells"] = [list(literal_cell[lit]) for lit in pool]
                if not pool:
                    result["status"] = "SOLVER_UNSAT_UNCERTIFIED"
                    record["outcome"] = "SOLVER_UNSAT_UNCERTIFIED"
                    record["frozen_after"] = len(frozen)
                    result["trace"].append(record)
                    publish()
                    break
                for literal in pool:
                    core_hits[literal] += 1
                count = max(1, math.ceil(len(pool) * core_fraction))
                reason = "unsat_core"
            else:
                pool = sorted(frozen)
                count = min(len(pool), max(1, math.ceil(len(pool) * timeout_fraction)))
                reason = "budget_relaxation" if pool else "unrestricted_budget_exhausted"

            removed = choose(pool, count) if count else []
            frozen.difference_update(removed)
            record["relaxation_reason"] = reason
            record["relaxed_count"] = len(removed)
            record["relaxed_cells"] = [
                {"row": literal_cell[lit][0], "col": literal_cell[lit][1],
                 "color": old_colors[literal_cell[lit]], "core_hits": core_hits[lit]}
                for lit in removed
            ]
            record["frozen_after"] = len(frozen)
            result["trace"].append(record)
            publish()
        else:
            result["status"] = "NO_WITNESS_WITHIN_BUDGET"
            publish()
        result["stats_cumulative"] = solver.accum_stats()
    publish()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--candidate", action="store_true",
                        help="accept a possibly invalid coloring as repair input, never as a witness")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--solver", choices=SUPPORTED_SOLVERS, default="g4")
    parser.add_argument("--budget-conflicts", type=int, default=20_000)
    parser.add_argument("--rounds", type=int, default=30)
    parser.add_argument("--policy", choices=("random", "structural", "blocked"), default="structural")
    parser.add_argument("--anchor", choices=(*ANCHORS, "random"), default="random")
    parser.add_argument("--core-fraction", type=float, default=0.15)
    parser.add_argument("--timeout-fraction", type=float, default=0.04)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source_bytes = args.input.read_bytes()
    payload = json.loads(source_bytes.decode("utf-8-sig"))
    if isinstance(payload, dict):
        orientation = payload.get("orientation", "paper-lower-left")
        if orientation != "paper-lower-left":
            raise ValueError(f"unsupported input orientation {orientation!r}")
        if payload.get("k", 3) != 3:
            raise ValueError("this repair experiment expects three colors")
        grid = payload["grid"]
    else:
        grid = payload
    result = run_repair(
        args.n, grid, seed=args.seed, solver_name=args.solver,
        budget_conflicts=args.budget_conflicts, rounds=args.rounds,
        policy=args.policy, anchor=args.anchor, core_fraction=args.core_fraction,
        timeout_fraction=args.timeout_fraction, checkpoint_path=args.output,
        source_file_sha256=hashlib.sha256(source_bytes).hexdigest(),
        candidate=args.candidate,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
