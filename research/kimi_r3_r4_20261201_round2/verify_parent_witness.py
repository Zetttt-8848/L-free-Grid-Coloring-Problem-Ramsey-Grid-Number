#!/usr/bin/env python3
"""Independently verify a T14 parent witness from literal coordinates."""

import argparse
import hashlib
import json
from pathlib import Path

TRANSLATIONS = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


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


def analyze(n, color_map):
    cells, ls = geometry(n)
    need(set(color_map) == set(cells), "color map does not equal the strict triangle")
    need(all(color in (0, 1, 2) for color in color_map.values()), "non-ternary color")
    proper = True
    rainbow_set = set()
    for corners in ls:
        word = tuple(color_map[cell] for cell in corners)
        if word[0] == word[1] == word[2]:
            proper = False
        if len(set(word)) == 3:
            rainbow_set.add(corners)
    return cells, ls, proper, rainbow_set


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.witness.read_bytes()
    witness = json.loads(raw)
    need(witness["n"] == 14, "this checker is scoped to T14")
    need(witness["budget"] == 16 and witness["facet_floor"] == 13, "unexpected budgets")
    supplied_cells = [tuple(cell) for cell in witness["cells"]]
    colors = witness["colors"]
    need(len(supplied_cells) == len(colors), "cell/color length mismatch")
    need(len(set(supplied_cells)) == len(supplied_cells), "duplicate supplied cell")
    color_map = dict(zip(supplied_cells, colors))
    cells, ls, proper, rainbow_set = analyze(14, color_map)
    need((len(cells), len(ls)) == (91, 364), "T14 geometry mismatch")
    need(proper, "witness contains a monochromatic L")
    need(len(rainbow_set) <= 16, "host rainbow budget exceeded")
    need(len(rainbow_set) == witness["rainbow_count"], "host rainbow count mismatch")
    facet_results = []
    source_cells, source_ls = geometry(13)
    for translation in TRANSLATIONS:
        a, b, _ = translation
        facet_cells = [(x + a + b, y + b) for x, y in source_cells]
        facet_ls = [tuple(facet_cells[v] for v in corners) for corners in source_ls]
        need(len(facet_cells) == 78 and len(facet_ls) == 286, "T13 facet geometry mismatch")
        count = sum(corners in rainbow_set for corners in facet_ls)
        need(count >= 13, "T13 facet floor violated")
        label = "a%d_b%d_c%d" % translation
        need(witness["facet_rainbow_counts"][label] == count, "recorded facet count mismatch")
        facet_results.append({"label": label, "translation": list(translation), "rainbow_count": count})
    extreme = ((1, 0), (13, 0), (13, 12))
    extreme_word = tuple(color_map[cell] for cell in extreme)
    if witness["branch"] == "bichromatic":
        need(set(extreme_word) == {0, 1}, "bichromatic normalization mismatch")
    elif witness["branch"] == "rainbow":
        need(extreme_word == (0, 1, 2), "rainbow normalization mismatch")
    else:
        raise ValueError("unknown normalized branch")
    _, _, negative_proper, _ = analyze(4, {(x, y): 0 for x in range(1, 4) for y in range(x)})
    need(not negative_proper, "all-zero negative control was not rejected")
    result = {
        "status": "FINITE-CHECKED",
        "n": 14,
        "cells": len(cells),
        "directed_Ls": len(ls),
        "proper": proper,
        "rainbow_count": len(rainbow_set),
        "facets": facet_results,
        "branch": witness["branch"],
        "extreme_word": list(extreme_word),
        "witness_sha256": hashlib.sha256(raw).hexdigest(),
        "cnf_sha256_recorded_in_witness": witness["cnf_sha256"],
        "scope": "T14 parent existence only; no extension, minimum, or full-square Ramsey claim",
        "negative_control": "All-zero T4 coloring contains a monochromatic L and is rejected",
    }
    output = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    if args.output:
        args.output.write_bytes(output)
    print(output.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
