#!/usr/bin/env python3
"""Independent literal coordinate checker for the round-4 equality predicate.

This file imports no experiment or earlier-round code. A witness is either a
91-character ternary row word or a JSON object with a top-level ``word`` field.
The row word follows T_n = {(x,y): 1 <= x < n, 0 <= y < x}, ordered by x then y.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


N = 14
TARGET = {
    "t": 16,
    "n0": 0,
    "n1": 0,
    "n2": 9,
    "n3": 7,
    "t0": 13,
    "t1": 13,
    "t2": 13,
    "v0": 3,
    "v1": 3,
    "v2": 3,
}


def cells() -> list[tuple[int, int]]:
    return [(x, y) for x in range(1, N) for y in range(x)]


def directed_ls() -> list[tuple[tuple[int, int], ...]]:
    points = set(cells())
    return [
        ((x, y), (x + d, y), (x + d, y + d))
        for x, y in cells()
        for d in range(1, N)
        if (x + d, y) in points and (x + d, y + d) in points
    ]


def facet_membership(corner: tuple[tuple[int, int], ...]) -> tuple[bool, ...]:
    (x, y), _, (top_x, top_y) = corner
    d = top_x - x
    assert top_y == y + d
    gaps = (x - y - 1, y, 13 - x - d)
    return tuple(gap > 0 for gap in gaps)


def canonical_first_use(word: str) -> str:
    labels: dict[str, str] = {}
    return "".join(labels.setdefault(c, str(len(labels))) for c in word)


def check_word(word: str) -> dict:
    cell_list = cells()
    if len(word) != len(cell_list):
        raise ValueError(f"expected {len(cell_list)} cells, received {len(word)}")
    if any(c not in "012" for c in word):
        raise ValueError("word must use only the symbols 0, 1, and 2")
    color = dict(zip(cell_list, word))
    corners = directed_ls()
    assert len(corners) == 364
    mono = []
    rainbow = []
    for index, corner in enumerate(corners):
        values = {color[p] for p in corner}
        if len(values) == 1:
            mono.append(index)
        if len(values) == 3:
            rainbow.append(index)
    counts = {f"n{j}": 0 for j in range(4)}
    excluded = [0, 0, 0]
    facet_counts = [0, 0, 0]
    memberships = [facet_membership(corners[index]) for index in rainbow]
    for flags in memberships:
        counts[f"n{sum(flags)}"] += 1
        for i, present in enumerate(flags):
            facet_counts[i] += int(present)
            if sum(flags) == 2 and not present:
                excluded[i] += 1
    measured = {
        "t": len(rainbow),
        **counts,
        **{f"t{i}": facet_counts[i] for i in range(3)},
        **{f"v{i}": excluded[i] for i in range(3)},
    }
    extreme = ((1, 0), (13, 0), (13, 12))
    extreme_colors = [color[p] for p in extreme]
    multiplicities = [0, 0, 0, 0]
    for corner in corners:
        multiplicities[sum(facet_membership(corner))] += 1
    identity_residuals = [
        facet_counts[i]
        - sum(flags[i] for flags in memberships)
        for i in range(3)
    ]
    return {
        "schema": "lgrid-round4-independent-coloring-check-v1",
        "n": N,
        "word": word,
        "word_sha256": hashlib.sha256(word.encode("ascii")).hexdigest(),
        "canonical_first_use_word": canonical_first_use(word),
        "canonical_first_use": canonical_first_use(word) == word,
        "all_three_colors_used": set(word) == set("012"),
        "proper": not mono,
        "monochromatic_l_indices": mono,
        "extreme_l_colors": extreme_colors,
        "extreme_l_bichromatic": len(set(extreme_colors)) == 2,
        "host_l_count": len(corners),
        "host_multiplicities": multiplicities,
        "central_l_count": sum(
            all(facet_membership(corner)) for corner in corners
        ),
        "count_identity_residual": measured["n3"]
        - (sum(facet_counts) - 2 * measured["t"] + 2 * measured["n0"] + measured["n1"]),
        "facet_incidence_residuals": identity_residuals,
        "exclusion_identity_residuals": [
            excluded[i] - sum(
                sum(flags) == 2 and not flags[i] for flags in memberships
            )
            for i in range(3)
        ],
        "counts": measured,
        "target_counts": TARGET,
        "count_mismatches": {
            key: {"actual": measured[key], "target": target}
            for key, target in TARGET.items()
            if measured[key] != target
        },
        "equality_predicate": (
            not mono
            and set(word) == set("012")
            and len(set(extreme_colors)) == 2
            and measured == TARGET
            and multiplicities == [1, 33, 165, 165]
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--word")
    source.add_argument("--witness", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.word is not None:
        word = args.word
    else:
        payload = json.loads(args.witness.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("word"), str):
            raise ValueError("witness JSON must be an object with a string word field")
        word = payload["word"]
    result = check_word(word)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(rendered, end="")


if __name__ == "__main__":
    main()
