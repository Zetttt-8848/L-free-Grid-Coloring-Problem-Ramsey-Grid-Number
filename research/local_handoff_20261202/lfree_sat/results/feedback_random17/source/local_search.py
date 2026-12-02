"""Weighted min-conflicts candidates for the paper's directed L problem.

This is a heuristic, not an UNSAT decision procedure.  Cell recoloring is an
existing method in Canakci et al., arXiv:2312.01159v1, section 3.  The dynamic
weights here are an experimental search component for subsequent CDCL repair;
neither novelty nor a performance improvement is asserted.

Only the standard library is required.  Triple order matches Encoding.triples
in solver.py: (r,c), (r+d,c), (r+d,c+d), with d > 0 and no wrapping.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import time


ANCHORS = ("top_left", "top_right", "bottom_left", "bottom_right")
ORIENTATION = "paper-lower-left"


def _triples(n):
    return [(r * n + c, (r + d) * n + c, (r + d) * n + c + d)
            for d in range(1, n) for r in range(n - d) for c in range(n - d)]


class _State:
    """Maintain the weighted cost of assigning each cell each color.

    cost[v][a] is the sum of weights of incident triples whose other two
    cells both have color a.  Thus a recoloring's objective difference is
    cost[v][new] - cost[v][old], with no full-grid scan.
    """

    def __init__(self, n, colors):
        self.n = n
        self.colors = list(colors)
        self.triples = _triples(n)
        self.weights = [1] * len(self.triples)
        self.incident = [[] for _ in self.colors]
        self.cost = [[0, 0, 0] for _ in self.colors]
        self.bad = []
        self.bad_position = [-1] * len(self.triples)
        self.weighted_violations = 0
        for index, triple in enumerate(self.triples):
            for at, cell in enumerate(triple):
                self.incident[cell].append(index)
                other_a, other_b = triple[(at + 1) % 3], triple[(at + 2) % 3]
                if self.colors[other_a] == self.colors[other_b]:
                    self.cost[cell][self.colors[other_a]] += 1
            a, b, c = triple
            if self.colors[a] == self.colors[b] == self.colors[c]:
                self._add_bad(index)
                self.weighted_violations += 1

    def _add_bad(self, index):
        if self.bad_position[index] < 0:
            self.bad_position[index] = len(self.bad)
            self.bad.append(index)

    def _remove_bad(self, index):
        position = self.bad_position[index]
        if position >= 0:
            last = self.bad.pop()
            if position < len(self.bad):
                self.bad[position] = last
                self.bad_position[last] = position
            self.bad_position[index] = -1

    def recolor(self, cell, new):
        old = self.colors[cell]
        if old == new:
            return
        self.weighted_violations += self.cost[cell][new] - self.cost[cell][old]
        # The changed cell's own cost depends only on the other cells.
        for index in self.incident[cell]:
            triple = self.triples[index]
            others = [v for v in triple if v != cell]
            u, v = others
            weight = self.weights[index]
            cu, cv = self.colors[u], self.colors[v]
            if old == cv:
                self.cost[u][old] -= weight
            if new == cv:
                self.cost[u][new] += weight
            if old == cu:
                self.cost[v][old] -= weight
            if new == cu:
                self.cost[v][new] += weight
            if new == cu == cv:
                self._add_bad(index)
            else:
                self._remove_bad(index)
        self.colors[cell] = new

    def reweight(self):
        """Raise each currently violated triple's weight by exactly one."""
        for index in self.bad:
            self.weights[index] += 1
            triple = self.triples[index]
            color = self.colors[triple[0]]
            for cell in triple:
                self.cost[cell][color] += 1
        self.weighted_violations += len(self.bad)

    def check(self):
        """Slow independent recomputation used only for internal QA."""
        reference = [[0, 0, 0] for _ in self.colors]
        reference_bad = set()
        reference_weighted = 0
        for index, triple in enumerate(self.triples):
            for cell in triple:
                for color in range(3):
                    if all(self.colors[v] == color for v in triple if v != cell):
                        reference[cell][color] += self.weights[index]
            if len({self.colors[v] for v in triple}) == 1:
                reference_bad.add(index)
                reference_weighted += self.weights[index]
        assert self.cost == reference, "incremental assignment costs differ"
        assert set(self.bad) == reference_bad, "incremental violation set differs"
        assert len(self.bad) == len(reference_bad), "duplicate violation index"
        assert self.weighted_violations == reference_weighted, "weighted cost differs"
        for index, position in enumerate(self.bad_position):
            if index in reference_bad:
                assert 0 <= position < len(self.bad) and self.bad[position] == index
            else:
                assert position == -1


def _initial_colors(n, input_grid, anchor, rng):
    source = [list(row) for row in input_grid]
    m = len(source)
    if not m or m > n or any(len(row) != m for row in source):
        raise ValueError("input_grid must be a nonempty square no larger than n")
    if any(type(a) is not int or not 0 <= a < 3 for row in source for a in row):
        raise ValueError("input_grid colors must be integer labels 0, 1, or 2")
    selected = rng.choice(ANCHORS) if anchor == "random" else anchor
    dr = n - m if selected.startswith("bottom") else 0
    dc = n - m if selected.endswith("right") else 0
    colors = [rng.randrange(3) for _ in range(n * n)]
    for r, row in enumerate(source):
        for c, color in enumerate(row):
            colors[(r + dr) * n + c + dc] = color
    return colors, selected, [dr, dc], m


def run_local(n, input_grid, seed=0, steps=50000, anchor="random", noise=0.05,
              weight_interval=1000):
    """Return the complete best candidate under a fixed recoloring budget.

    A source coloring is merely an initial placement. Every cell, including
    every source cell, remains mutable. Best means the fewest *unweighted*
    monochromatic triples, even while moves use the dynamically weighted cost.
    Repeating arguments reproduces the grid and trace; elapsed time can differ.
    A zero-violation candidate still requires the independent verifier.
    """
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    if type(steps) is not int or steps < 0:
        raise ValueError("steps must be a nonnegative integer")
    if type(weight_interval) is not int or weight_interval < 0:
        raise ValueError("weight_interval must be a nonnegative integer")
    if type(noise) not in (int, float) or not math.isfinite(noise) or not 0 <= noise <= 1:
        raise ValueError("noise must be a finite number in [0, 1]")
    if anchor not in (*ANCHORS, "random"):
        raise ValueError(f"anchor must be one of {(*ANCHORS, 'random')}")
    started = time.perf_counter()
    setup_rng = random.Random(seed)
    move_rng = random.Random(seed ^ 0xA11CE)
    initial, selected, offset, source_n = _initial_colors(n, input_grid, anchor, setup_rng)
    state = _State(n, initial)
    initial_violations = len(state.bad)
    best_violations = initial_violations
    best_colors = state.colors[:]
    best_step = performed = weight_updates = 0
    trace = []

    def record(step, event):
        trace.append({"step": step, "event": event,
                      "violations": len(state.bad), "best_violations": best_violations,
                      "weighted_violations": state.weighted_violations,
                      "maximum_weight": max(state.weights, default=0)})

    record(0, "initial")
    for step in range(1, steps + 1):
        if not state.bad:
            break
        triple = state.triples[move_rng.choice(state.bad)]
        moves = [(cell, color) for cell in triple for color in range(3)
                 if color != state.colors[cell]]
        if move_rng.random() < noise:
            cell, color = move_rng.choice(moves)
        else:
            deltas = [state.cost[v][a] - state.cost[v][state.colors[v]] for v, a in moves]
            minimum = min(deltas)
            cell, color = move_rng.choice([move for move, delta in zip(moves, deltas)
                                           if delta == minimum])
        state.recolor(cell, color)
        performed = step
        if len(state.bad) < best_violations:
            best_violations = len(state.bad)
            best_colors = state.colors[:]
            best_step = step
            record(step, "improvement")
        if weight_interval and step % weight_interval == 0 and state.bad:
            state.reweight()
            weight_updates += 1
            record(step, "reweight")
    record(performed, "finished")
    # Recount the saved candidate, which may be better than the final state.
    recounted = sum(best_colors[a] == best_colors[b] == best_colors[c]
                    for a, b, c in state.triples)
    if recounted != best_violations:
        raise RuntimeError("saved candidate's violation count is inconsistent")
    return {
        "status": "HEURISTIC_SOLUTION_CANDIDATE" if best_violations == 0
                  else "HEURISTIC_NEAR_SOLUTION",
        "method": "weighted_cell_min_conflicts", "n": n, "k": 3,
        "orientation": ORIENTATION, "seed": seed, "source_n": source_n,
        "anchor": selected, "offset": offset, "noise": noise,
        "weight_interval": weight_interval, "weight_updates": weight_updates,
        "steps_requested": steps, "steps": performed, "best_step": best_step,
        "initial_violations": initial_violations, "best_violations": best_violations,
        "final_violations": len(state.bad), "triples": len(state.triples),
        "grid": [best_colors[r * n:(r + 1) * n] for r in range(n)],
        "trace": trace, "elapsed_seconds": time.perf_counter() - started,
        "all_cells_mutable": True, "independently_verified": False,
        "nonexistence_certified": False,
        "scope_note": "Heuristic candidate only; failure or residual violations do not prove UNSAT. "
                      "Any zero-violation candidate requires the separate verifier before a lower-bound claim.",
    }


def self_test():
    """Exercise random recoloring and reweighting against full recomputation."""
    rng = random.Random(81731)
    state = _State(6, [rng.randrange(3) for _ in range(36)])
    state.check()
    for step in range(250):
        state.recolor(rng.randrange(36), rng.randrange(3))
        if step % 7 == 0:
            state.reweight()
        state.check()
    trivial = run_local(1, [[2]], steps=10)
    assert trivial["best_violations"] == 0 and trivial["steps"] == 0
    first = run_local(7, [[0, 1], [1, 2]], seed=91, steps=200, weight_interval=7)
    second = run_local(7, [[0, 1], [1, 2]], seed=91, steps=200, weight_interval=7)
    assert first["grid"] == second["grid"] and first["trace"] == second["trace"]
    assert first["steps"] <= 200
    assert first["best_violations"] <= first["initial_violations"]
    return {"status": "PASS", "incremental_updates_checked": 250,
            "checks": ["cost_table", "bad_triples", "weighted_total", "bad_index",
                       "deterministic_grid_and_trace", "step_budget", "trivial_solution"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--steps", type=int, default=50000)
    parser.add_argument("--anchor", choices=(*ANCHORS, "random"), default="random")
    parser.add_argument("--noise", type=float, default=0.05)
    parser.add_argument("--weight-interval", type=int, default=1000)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        print(json.dumps(self_test()))
        return
    if args.n is None or args.input is None or args.output is None:
        parser.error("--n, --input and --output are required unless --self-test is used")
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        if data.get("orientation", ORIENTATION) != ORIENTATION:
            parser.error("input orientation must be paper-lower-left")
        grid = data["grid"]
    else:
        grid = data
    result = run_local(args.n, grid, args.seed, args.steps, args.anchor,
                       args.noise, args.weight_interval)
    result["input_path"] = str(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.output)
    print(json.dumps({key: value for key, value in result.items() if key not in ("grid", "trace")}))


if __name__ == "__main__":
    main()
