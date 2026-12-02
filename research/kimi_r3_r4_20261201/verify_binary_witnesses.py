#!/usr/bin/env python3
"""Independently check proper binary strict-source witness colorings.

Scope: existence/span upper bounds only. This checker does not inspect the
refutation trees and therefore does not prove minimum spans or interval
capacities. It is deliberately independent of the upstream verifier.
"""

import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "research" / "binary_source_spans_20261126" / "witnesses_k2_k16.json"


def source_l_violations(marks, coloring):
    """Return all monochromatic Ls on V(A), enumerated from the definition."""
    mark_set = set(marks)
    cells = {(v, u): c for v, u, c in coloring}
    violations = []
    checked = 0
    for u, v in itertools.combinations(marks, 2):
        for t in range(1, max(marks) - v + 1):
            if u + t not in mark_set or v + t not in mark_set:
                continue
            triple = ((v, u), (v + t, u), (v + t, u + t))
            checked += 1
            colors = [cells[cell] for cell in triple]
            if colors[0] == colors[1] == colors[2]:
                violations.append({"L": triple, "color": colors[0]})
    return checked, violations


def check_record(record, claimed_e):
    k = record["k"]
    marks = record["witness_A"]
    coloring = [tuple(item) for item in record["witness_coloring"]]
    assert k == len(marks) >= 2
    assert marks == sorted(set(marks))
    assert marks[0] == 0
    assert marks[-1] == record["min_span_e_k"] == claimed_e[str(k)]
    expected = {(v, u) for u, v in itertools.combinations(marks, 2)}
    actual = [(v, u) for v, u, _ in coloring]
    assert len(actual) == len(set(actual)) == k * (k - 1) // 2
    assert set(actual) == expected
    assert all(c in (0, 1) for _, _, c in coloring)
    checked, violations = source_l_violations(marks, coloring)
    assert not violations, (k, violations[:3])
    return {
        "k": k,
        "marks": marks,
        "span": marks[-1],
        "colored_source_cells": len(coloring),
        "L_triples_checked": checked,
        "monochromatic_L_count": 0,
    }


def self_test():
    # On A={0,1,2}, the all-zero source coloring has the L with u=0,v=1,t=1.
    marks = [0, 1, 2]
    coloring = [(1, 0, 0), (2, 0, 0), (2, 1, 0)]
    checked, violations = source_l_violations(marks, coloring)
    assert checked == 1 and len(violations) == 1


def main():
    self_test()
    raw = INPUT.read_bytes()
    data = json.loads(raw)
    records = data["witnesses"]
    assert [r["k"] for r in records] == list(range(2, 17))
    checked = [check_record(record, data["e_k"]) for record in records]
    result = {
        "status": "PASS",
        "scope": "Properness and span upper bounds for the 15 explicit witnesses, k=2..16",
        "not_checked": "Minimum-span refutations, exact e_k, exact C(n), and full-square Ramsey bounds",
        "input": INPUT.relative_to(ROOT).as_posix(),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "self_test": "A synthetic monochromatic L was detected",
        "witnesses_checked": len(checked),
        "source_cells_checked": sum(r["colored_source_cells"] for r in checked),
        "L_triples_checked": sum(r["L_triples_checked"] for r in checked),
        "e16_witness_span": checked[-1]["span"],
        "records": checked,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
