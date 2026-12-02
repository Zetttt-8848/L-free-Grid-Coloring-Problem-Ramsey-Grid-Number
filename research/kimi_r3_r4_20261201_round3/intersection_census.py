#!/usr/bin/env python3
"""Reconstruct T14 facet intersections and audit the central-floor arithmetic."""

import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "research" / "boundary_certificates_20261115" / "triangle_literal_examples.json"
OUT = HERE / "results"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def geometry(n):
    cells = [(x, y) for x in range(1, n) for y in range(x)]
    ls = [
        ((x, y), (x + d, y), (x + d, y + d))
        for x, y in cells
        for d in range(1, n - x)
    ]
    return cells, ls


def colors_from_rows(n, rows):
    cells, _ = geometry(n)
    need(len(rows) == n - 1, "wrong row count")
    need(all(len(row) == x for x, row in enumerate(rows, 1)), "wrong row length")
    colors = [int(rows[x - 1][y]) for x, y in cells]
    need(all(color in (0, 1, 2) for color in colors), "non-ternary color")
    return cells, colors


def analyze(n, colors):
    cells, ls = geometry(n)
    need(len(colors) == len(cells), "wrong color-word length")
    index = {cell: i for i, cell in enumerate(cells)}
    proper = True
    rainbows = set()
    for corners in ls:
        word = tuple(colors[index[cell]] for cell in corners)
        if word[0] == word[1] == word[2]:
            proper = False
        if len(set(word)) == 3:
            rainbows.add(corners)
    return cells, ls, proper, rainbows


def host_facets(ls):
    facets = [set(), set(), set()]
    multiplicities = Counter()
    for corners in ls:
        (x, y), second, third = corners
        d = second[0] - x
        need(second == (x + d, y) and third == (x + d, y + d), "directed-L orientation mismatch")
        need(d > 0, "nonpositive step")
        gaps = (x - y - 1, y, 13 - x - d)
        multiplicity = 0
        for i in range(3):
            if gaps[i] > 0:
                facets[i].add(corners)
                multiplicity += 1
        multiplicities[multiplicity] += 1
    return facets, multiplicities


def integer_relaxation():
    accepted = 0
    refinable = 0
    minimum_base_slack = None
    minimum_refined_slack = None
    minimum_central = None
    by_total = Counter()
    equality_types = set()
    for n0 in range(2):
        for n1, n2, n3 in itertools.product(range(17), repeat=3):
            total = n0 + n1 + n2 + n3
            if total > 16 or n1 + 2 * n2 + 3 * n3 < 39:
                continue
            base_floor = 39 - 2 * total
            refined_floor = base_floor + 2 * n0 + n1
            base_slack = n3 - base_floor
            refined_slack = n3 - refined_floor
            need(base_slack >= 0 and refined_slack >= 0, "central-floor integer counterexample")
            accepted += 1
            by_total[total] += 1
            minimum_base_slack = base_slack if minimum_base_slack is None else min(minimum_base_slack, base_slack)
            minimum_refined_slack = refined_slack if minimum_refined_slack is None else min(minimum_refined_slack, refined_slack)
            minimum_central = n3 if minimum_central is None else min(minimum_central, n3)
            if n3 == 7:
                equality_types.add((total, n0, n1, n2, n3))

            # u_i counts type-n1 rainbows lying only in facet i; v_i counts
            # type-n2 rainbows excluded exactly from facet i.
            splits_exist = False
            for u0 in range(n1 + 1):
                for u1 in range(n1 - u0 + 1):
                    u = (u0, u1, n1 - u0 - u1)
                    for v0 in range(n2 + 1):
                        for v1 in range(n2 - v0 + 1):
                            v = (v0, v1, n2 - v0 - v1)
                            if all(n3 + n2 - v[i] + u[i] >= 13 for i in range(3)):
                                splits_exist = True
                                break
                        if splits_exist:
                            break
                    if splits_exist:
                        break
                if splits_exist:
                    break
            need(splits_exist, "aggregate vector lacks a labelled facet refinement")
            refinable += 1

    expected_floors = {13: 13, 14: 11, 15: 9, 16: 7}
    need(all(39 - 2 * t == c for t, c in expected_floors.items()), "floor table arithmetic mismatch")
    need(accepted == 76 and refinable == accepted, "aggregate relaxation size mismatch")
    need(minimum_central == 7, "aggregate central minimum mismatch")
    need(equality_types == {(16, 0, 0, 9, 7)}, "central equality type mismatch")
    return {
        "scope": "Aggregate count projection with existential labelled facet refinements; not an enumeration of colorings",
        "accepted_integer_tuples": accepted,
        "accepted_tuples_by_total": {str(t): by_total[t] for t in sorted(by_total)},
        "accepted_tuples_with_individual_facet_refinement": refinable,
        "minimum_c_minus_39_plus_2t": minimum_base_slack,
        "minimum_refined_central_slack": minimum_refined_slack,
        "minimum_central_count": minimum_central,
        "central_count_7_equality_types": [list(item) for item in sorted(equality_types)],
        "floors_for_totals_13_through_16": expected_floors,
    }


def main():
    host_cells, host_ls = geometry(14)
    need((len(host_cells), len(host_ls)) == (91, 364), "T14 geometry mismatch")
    facets, multiplicities = host_facets(host_ls)
    need(all(len(facet) == 286 for facet in facets), "facet cardinality mismatch")
    need(all(len(set(host_ls) - facet) == 78 for facet in facets), "facet exterior mismatch")

    source_cells, source_ls = geometry(11)
    central_cells = [(x + 2, y + 1) for x, y in source_cells]
    central_ls = [
        ((x + 2, y + 1), (x + d + 2, y + 1), (x + d + 2, y + d + 1))
        for (x, y), (x1, y1), (x2, y2) in source_ls
        for d in [x1 - x]
        if (x1, y1) == (x + d, y) and (x2, y2) == (x + d, y + d)
    ]
    triple = facets[0] & facets[1] & facets[2]
    need(len(central_cells) == 55 and len(set(central_cells)) == 55, "central cell count mismatch")
    need(len(central_ls) == 165 and len(set(central_ls)) == 165, "central L count mismatch")
    need(set(central_ls) == triple, "triple-facet Ls are not exactly the central T11")
    need(all(cell in central_cells for corners in central_ls for cell in corners), "central L uses an exterior cell")

    source_raw = SOURCE.read_bytes()
    extension_path = ROOT / "research" / "weak_triangle_20261123" / "data" / "order14_extension_minima.json"
    extension_raw = extension_path.read_bytes()
    examples = json.loads(source_raw)
    extension = json.loads(extension_raw)
    _, colors13 = colors_from_rows(13, examples["13"])
    _, _, proper13, rainbows13 = analyze(13, colors13)
    need(proper13 and len(rainbows13) == 11, "T13 inherited witness mismatch")

    witness_words = [("W0", "".join(examples["14"]))]
    for entry in extension:
        if entry["minimum"] == 17 and all(entry["witness"] != word for _, word in witness_words):
            witness_words.append((f"W{len(witness_words)}", entry["witness"]))
    need(len(witness_words) == 3, "expected three distinct saved T14 17-rainbow words")
    witness_records = []
    for label, word in witness_words:
        need(len(word) == 91 and set(word) <= set("012"), "invalid T14 witness word")
        _, _, proper14, rainbows14 = analyze(14, [int(color) for color in word])
        need(proper14 and len(rainbows14) == 17, "T14 inherited witness mismatch")
        total = len(rainbows14)
        facet_counts = [len(rainbows14 & facet) for facet in facets]
        central_count = len(rainbows14 & triple)
        membership = Counter(sum(corners in facet for facet in facets) for corners in rainbows14)
        outside_incidence = sum(total - count for count in facet_counts)
        pairwise_counts = [len(rainbows14 & facets[i] & facets[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
        need(total - central_count <= outside_incidence, "outside-incidence identity failed")
        need(central_count == sum(facet_counts) - 2 * total + 2 * membership[0] + membership[1], "exact central identity failed")
        floors_satisfied = all(count >= 13 for count in facet_counts)
        if floors_satisfied:
            need(central_count >= 39 - 2 * total + 2 * membership[0] + membership[1], "refined central floor failed")
        witness_records.append({
            "label": label,
            "word": word,
            "proper": proper14,
            "rainbow_count": total,
            "facet_rainbow_counts": facet_counts,
            "central_T11_rainbow_count": central_count,
            "noncentral_rainbow_count": total - central_count,
            "outside_facet_incidence": outside_incidence,
            "rainbows_by_facet_multiplicity": {str(k): membership[k] for k in range(4)},
            "pairwise_intersection_counts": pairwise_counts,
            "facet_floor_13_satisfied": floors_satisfied,
            "exact_central_identity_rhs": sum(facet_counts) - 2 * total + 2 * membership[0] + membership[1],
        })

    _, _, zero_proper, _ = analyze(4, [0] * 6)
    need(not zero_proper, "all-zero negative control was not rejected")
    result = {
        "status": "FINITE-CHECKED",
        "scope": "Literal T14 facet geometry, central-floor arithmetic, and three inherited witnesses; no existence or Ramsey theorem",
        "host": {
            "cells": len(host_cells),
            "directed_Ls": len(host_ls),
            "facet_L_counts": [len(facet) for facet in facets],
            "facet_external_L_counts": [len(set(host_ls) - facet) for facet in facets],
            "host_population_by_facet_multiplicity": {str(k): multiplicities[k] for k in sorted(multiplicities)},
            "central_T11": {
                "embedding": "(X,Y)->(X+2,Y+1)",
                "cells": len(central_cells),
                "directed_Ls": len(central_ls),
                "equals_triple_facet_L_set": True,
            },
        },
        "integer_relaxation": integer_relaxation(),
        "literal_T13": {"proper": proper13, "rainbow_count": len(rainbows13)},
        "literal_T14_witnesses": witness_records,
        "negative_control": "All-zero T4 coloring contains a monochromatic L and is rejected",
        "source_sha256": {
            "triangle_literal_examples.json": hashlib.sha256(source_raw).hexdigest(),
            "order14_extension_minima.json": hashlib.sha256(extension_raw).hexdigest(),
        },
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (OUT / "intersection_census.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
