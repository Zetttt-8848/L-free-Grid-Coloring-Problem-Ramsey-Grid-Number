#!/usr/bin/env python3
"""Standalone literal verifier for a candidate round-4 rainbow support.

This module imports no production or earlier-round code. A valid support is
not claimed to extend to a proper coloring.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]
W0_SOURCE = ROOT / "research/boundary_certificates_20261115/triangle_literal_examples.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def host_cells() -> list[tuple[int, int]]:
    return [(x, y) for x in range(1, 14) for y in range(x)]


def host_ls() -> list[tuple[tuple[int, int], ...]]:
    points = set(host_cells())
    result = []
    for x, y in host_cells():
        for d in range(1, 14):
            corner = ((x, y), (x + d, y), (x + d, y + d))
            if all(p in points for p in corner):
                result.append(corner)
    return result


def facet_gaps(corner: tuple) -> tuple[int, int, int]:
    (x, y), (right_x, _), (top_x, top_y) = corner
    d = top_x - x
    require(right_x == top_x and top_y == y + d, "invalid directed L")
    return x - y - 1, y, 13 - x - d


def all_margins(total: int) -> list[tuple[int, int, int]]:
    return [
        (a, b, total - a - b)
        for a in range(total + 1)
        for b in range(total + 1 - a)
    ]


def translated_source_ls(order: int, margin: tuple[int, int, int]) -> set[tuple]:
    a, b, c = margin
    require(a + b + c == 14 - order, "wrong margin sum")
    result = set()
    for X in range(1, order):
        for Y in range(X):
            for d in range(1, order - X):
                # Translation by (a+b,b) in cell coordinates is addition of
                # (a,b,c) to every barycentric cell coordinate.
                result.add((
                    (X + a + b, Y + b),
                    (X + d + a + b, Y + b),
                    (X + d + a + b, Y + d + b),
                ))
    return result


def evaluate_support(indices: list[int]) -> dict:
    corners = host_ls()
    require(len(corners) == 364, "host census mismatch")
    require(len(indices) == len(set(indices)), "duplicate support indices")
    require(all(type(i) is int and 0 <= i < len(corners) for i in indices), "invalid support index")
    selected = set(indices)
    gaps = [facet_gaps(corner) for corner in corners]
    multiplicity = [sum(g > 0 for g in gap) for gap in gaps]
    require([multiplicity.count(j) for j in range(4)] == [1, 33, 165, 165], "multiplicity mismatch")
    counts = {
        f"n{j}": sum(i in selected and multiplicity[i] == j for i in range(364))
        for j in range(4)
    }
    t = len(selected)
    facet_counts = [
        sum(i in selected and gaps[i][side] > 0 for i in range(364))
        for side in range(3)
    ]
    v = [
        sum(
            i in selected and multiplicity[i] == 2 and gaps[i][side] == 0
            for i in range(364)
        )
        for side in range(3)
    ]
    copies = {}
    literal_central = None
    for order in (11, 12):
        for margin in all_margins(14 - order):
            literal = translated_source_ls(order, margin)
            by_gaps = {
                corner for corner, gap in zip(corners, gaps)
                if all(gap[i] >= margin[i] for i in range(3))
            }
            require(literal == by_gaps, f"literal translation mismatch {order} {margin}")
            require(len(literal) == (165 if order == 11 else 220), "source L census mismatch")
            copies[f"T{order}:{margin}"] = sum(
                i in selected and corners[i] in literal for i in range(364)
            )
            if order == 11 and margin == (1, 1, 1):
                literal_central = literal
    require(len(copies) == 16, "translated-copy census mismatch")
    central_positions = {i for i in range(364) if multiplicity[i] == 3}
    require(literal_central == {corners[i] for i in central_positions}, "central identity failed")
    alpha = [sum(g >= 2 for g in gap) for gap in gaps]
    beta = [sum(g >= 3 for g in gap) for gap in gaps]
    A = sum(alpha[i] for i in selected)
    B = sum(beta[i] for i in selected)
    A3 = sum(alpha[i] for i in selected if multiplicity[i] == 3)
    aggregate = {"A": A, "B": B, "A2": A - A3, "A3": A3}
    identity_residual = counts["n3"] - (
        sum(facet_counts) - 2 * t + 2 * counts["n0"] + counts["n1"]
    )
    exact = (
        t == 16
        and counts == {"n0": 0, "n1": 0, "n2": 9, "n3": 7}
        and facet_counts == [13, 13, 13]
        and v == [3, 3, 3]
        and identity_residual == 0
    )
    floors = all(
        value >= (7 if name.startswith("T11") else 10)
        for name, value in copies.items()
    )
    return {
        "schema": "lgrid-round4-independent-support-check-v1",
        "selected_l_indices": sorted(selected),
        "support_sha256": hashlib.sha256(
            json.dumps(sorted(selected), separators=(",", ":")).encode("ascii")
        ).hexdigest(),
        "host_ls_sha256": hashlib.sha256(
            json.dumps(corners, separators=(",", ":")).encode("ascii")
        ).hexdigest(),
        "t": t,
        "counts": counts,
        "facet_counts": facet_counts,
        "v": v,
        "central_count": counts["n3"],
        "count_identity_residual": identity_residual,
        "translated_copy_counts": copies,
        "translated_floors_satisfied": floors,
        "aggregate_values": aggregate,
        "aggregate_checks": {
            "A_at_least_30": A >= 30,
            "A_B_A3_at_least_63": A + B + A3 >= 63,
            "A3_at_least_12": A3 >= 12,
            "A2_at_least_9": A - A3 >= 9,
        },
        "equality_support": exact,
        "valid_equality_support_with_translated_floors": exact and floors,
        "proper_coloring_claim": False,
        "scope_note": "This checks positions only; it neither constructs nor excludes a proper coloring beyond this exact support input.",
    }


def controls() -> dict:
    corners = host_ls()
    color = dict(zip(host_cells(), "".join(json.loads(W0_SOURCE.read_bytes())["14"])))
    support = []
    for i, corner in enumerate(corners):
        values = {color[p] for p in corner}
        require(len(values) > 1, "archived W0 is not proper")
        if len(values) == 3:
            support.append(i)
    result = evaluate_support(support)
    require(result["t"] == 17 and not result["equality_support"], "W0 control failed")
    empty = evaluate_support([])
    require(not empty["equality_support"] and not empty["translated_floors_satisfied"], "empty control failed")
    for malformed in ([0, 0], [-1], [364], [0.0]):
        try:
            evaluate_support(malformed)
        except RuntimeError:
            pass
        else:
            raise RuntimeError(f"malformed support accepted: {malformed}")
    return {
        "status": "PASS",
        "w0_support_size": result["t"],
        "w0_equality_support": result["equality_support"],
        "empty_support_rejected": True,
        "malformed_supports_rejected": [[0, 0], [-1], [364], [0.0]],
        "host_ls_sha256": result["host_ls_sha256"],
        "note": "Controls only; no target support has been certified.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--support", type=Path)
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    require(args.controls != (args.support is not None), "choose exactly one of --controls and --support")
    if args.controls:
        result = controls()
    else:
        payload = json.loads(args.support.read_text(encoding="utf-8"))
        require(isinstance(payload, dict) and isinstance(payload.get("selected_l_indices"), list),
                "support JSON needs selected_l_indices")
        result = evaluate_support(payload["selected_l_indices"])
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(rendered, end="")


if __name__ == "__main__":
    main()
