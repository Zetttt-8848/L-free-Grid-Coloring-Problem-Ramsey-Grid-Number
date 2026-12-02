#!/usr/bin/env python3
"""Exhaustive regressions for the T14 facet-floor parent encoder."""

import itertools
import json
from pathlib import Path

from near_extremal_14 import ParentFormula, facet_geometry, physical_counts, triangle

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


def satisfies(formula, assignment):
    need(set(assignment) == set(range(1, formula.nv + 1)), "incomplete assignment")
    return all(any(assignment[abs(lit)] == (lit > 0) for lit in clause) for clause in formula.clauses)


def lower_counter_truth_tables():
    records = []
    for k in (0, 2):
        formula = ParentFormula.__new__(ParentFormula)
        formula.clauses = []
        formula.nv = 4
        formula.facet_counters = {}
        flags = [1, 2, 3, 4]
        formula.add_lower_counter(flags, k, "test")
        auxiliary = list(formula.facet_counters["test"].values())
        accepted_words = 0
        for bits in itertools.product((False, True), repeat=4):
            models = []
            for aux_bits in itertools.product((False, True), repeat=len(auxiliary)):
                assignment = dict(zip(flags + auxiliary, bits + aux_bits))
                if satisfies(formula, assignment):
                    models.append(assignment)
            need(len(models) == int(sum(bits) >= k), f"lower-counter mismatch at k={k}, flags={bits}")
            if models:
                accepted_words += 1
                for (i, j), variable in formula.facet_counters["test"].items():
                    need(models[0][variable] == (sum(bits[:i]) >= j), f"lower-counter value mismatch at {(i, j)}")
        records.append({"floor": k, "assignments_enumerated": 2 ** (4 + len(auxiliary)), "accepted_flag_words": accepted_words})
    return records


def geometry_regression():
    host_cells, host_ls = triangle(14)
    host_index = {cell: i for i, cell in enumerate(host_cells)}
    host_l_position = {corners: i for i, corners in enumerate(host_ls)}
    host_coordinate_ls = {tuple(host_cells[v] for v in corners) for corners in host_ls}
    facets = facet_geometry(14)
    need((len(host_cells), len(host_ls)) == (91, 364), "T14 geometry mismatch")
    need(len(host_coordinate_ls) == 364, "duplicate host L")
    need(len(facets) == 3, "wrong facet count")
    records = []
    for facet in facets:
        need(len(facet["cells"]) == 78, "T13 cell count mismatch")
        need(len(facet["ls"]) == 286, "T13 L count mismatch")
        need(len(set(facet["cells"])) == 78, "duplicate facet cell")
        need(set(facet["cells"]).issubset(host_cells), "facet cell outside host")
        mapped = {tuple(host_index[cell] for cell in corners) for corners in facet["ls"]}
        need(len(mapped) == 286, "duplicate mapped facet L")
        need(mapped.issubset(host_l_position), "facet L outside host")
        axis = facet["translation"].index(1)
        expected = set()
        outside = set()
        for (x, y), (x1, y1), (x2, y2) in host_coordinate_ls:
            d = x1 - x
            need((x1, y1) == (x + d, y) and (x2, y2) == (x + d, y + d), "host L orientation mismatch")
            gaps = (x - y - 1, y, 13 - x - d)
            corners = ((x, y), (x1, y1), (x2, y2))
            (expected if gaps[axis] > 0 else outside).add(tuple(host_index[cell] for cell in corners))
        need(mapped == expected, "facet Ls do not equal the exact barycentric-margin subset")
        need(len(outside) == 78, "facet inside/outside partition mismatch")
        records.append({"translation": list(facet["translation"]), "cells": 78, "directed_Ls": 286, "outside_host_Ls": 78})
    need({tuple(record["translation"]) for record in records} == {(1, 0, 0), (0, 1, 0), (0, 0, 1)}, "facet translation coverage mismatch")
    return {"host_cells": 91, "host_directed_Ls": 364, "facets": records}


def facet_q_indices(n):
    cells, ls = triangle(n)
    index = {cell: i for i, cell in enumerate(cells)}
    position = {corners: i for i, corners in enumerate(ls)}
    return [
        [position[tuple(index[cell] for cell in corners)] for corners in facet["ls"]]
        for facet in facet_geometry(n)
    ]


def assignment_from_colors(formula, colors):
    _, rainbows = physical_counts(formula.n, colors)
    rainbow_set = set(rainbows)
    assignment = {}
    for variables, color in zip(formula.color, colors):
        for c, variable in enumerate(variables):
            assignment[variable] = c == color
    q_values = []
    for corners, q in zip(formula.ls, formula.q):
        value = corners in rainbow_set
        assignment[q] = value
        q_values.append(value)
    for (i, j), variable in formula.counter.items():
        assignment[variable] = sum(q_values[:i]) >= j
    for facet in formula.facets:
        facet_values = [q_values[i] for i in facet["q_indices"]]
        for (i, j), variable in formula.facet_counters[facet["label"]].items():
            assignment[variable] = sum(facet_values[:i]) >= j
    return assignment


def small_parent_control():
    n = 5
    cells, ls = triangle(n)
    q_indices = facet_q_indices(n)
    chosen = None
    for colors in itertools.product(range(3), repeat=len(cells)):
        proper, rainbows = physical_counts(n, colors)
        if not proper:
            continue
        rainbow_set = set(rainbows)
        counts = [sum(ls[i] in rainbow_set for i in indices) for indices in q_indices]
        if min(counts) >= 1 and min(counts) < 4:
            if chosen is None or len(rainbows) < chosen[1]:
                chosen = (colors, len(rainbows), counts)
    need(chosen is not None, "no small parent control found")
    colors, total, counts = chosen
    positive = ParentFormula(n=n, budget=total, facet_floor=1, branch="none")
    positive_assignment = assignment_from_colors(positive, colors)
    need(satisfies(positive, positive_assignment), "small parent positive control rejected")
    negative_floor = min(counts) + 1
    negative = ParentFormula(n=n, budget=total, facet_floor=negative_floor, branch="none")
    negative_assignment = assignment_from_colors(negative, colors)
    need(not satisfies(negative, negative_assignment), "small parent negative control accepted")
    return {
        "n": n,
        "colors": list(colors),
        "rainbow_count": total,
        "facet_rainbow_counts": counts,
        "positive_floor": 1,
        "negative_floor": negative_floor,
    }


def main():
    result = {
        "status": "PASS",
        "scope": "Facet geometry and lower-counter regressions; not a T14 existence result",
        "geometry": geometry_regression(),
        "lower_counters": lower_counter_truth_tables(),
        "small_parent_control": small_parent_control(),
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (HERE / "results").mkdir(parents=True, exist_ok=True)
    (HERE / "results" / "regression_results.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
