#!/usr/bin/env python3
"""Independently verify an order-15 proper-coloring witness from coordinates."""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


def analyze(n, color_map):
    cells = [(x, y) for x in range(1, n) for y in range(x)]
    need(set(color_map) == set(cells), "color map does not equal the strict triangle")
    need(all(color in (0, 1, 2) for color in color_map.values()), "non-ternary color")
    ls = [
        ((x, y), (x + d, y), (x + d, y + d))
        for x, y in cells
        for d in range(1, n - x)
    ]
    proper = True
    rainbows = []
    for corners in ls:
        word = tuple(color_map[cell] for cell in corners)
        if word[0] == word[1] == word[2]:
            proper = False
        if len(set(word)) == 3:
            rainbows.append(corners)
    return cells, ls, proper, rainbows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.witness.read_bytes()
    witness = json.loads(raw)
    need(witness["n"] == 15, "this checker is scoped to order 15")
    need(witness["budget"] == 16, "unexpected rainbow budget")
    supplied_cells = [tuple(cell) for cell in witness["cells"]]
    supplied_colors = witness["colors"]
    need(len(supplied_cells) == len(supplied_colors), "cell/color length mismatch")
    need(len(set(supplied_cells)) == len(supplied_cells), "duplicate supplied cell")
    color_map = dict(zip(supplied_cells, supplied_colors))
    cells, ls, proper, rainbows = analyze(15, color_map)
    need(len(cells) == 105, "unexpected order-15 cell count")
    need(len(ls) == 455, "unexpected order-15 directed-L count")
    need(proper, "witness contains a monochromatic directed L")
    need(len(rainbows) <= 16, "witness exceeds 16 rainbow Ls")
    need(len(rainbows) == witness["rainbow_count"], "recorded rainbow count mismatch")
    extreme = ((1, 0), (14, 0), (14, 13))
    extreme_word = tuple(color_map[cell] for cell in extreme)
    if witness["branch"] == "bichromatic":
        need(set(extreme_word) == {0, 1}, "bichromatic normalization mismatch")
    elif witness["branch"] == "rainbow":
        need(extreme_word == (0, 1, 2), "rainbow normalization mismatch")
    else:
        raise ValueError("unknown normalized branch")
    negative_cells, negative_ls, negative_proper, _ = analyze(
        4, {(x, y): 0 for x in range(1, 4) for y in range(x)}
    )
    need(len(negative_cells) == 6 and len(negative_ls) == 4, "negative-control geometry mismatch")
    need(not negative_proper, "all-zero negative control was not rejected")
    result = {
        "status": "FINITE-CHECKED",
        "n": 15,
        "cells": len(cells),
        "directed_Ls": len(ls),
        "proper": proper,
        "rainbow_count": len(rainbows),
        "branch": witness["branch"],
        "extreme_word": list(extreme_word),
        "witness_sha256": hashlib.sha256(raw).hexdigest(),
        "cnf_sha256_recorded_in_witness": witness["cnf_sha256"],
        "scope": "Witness existence only; refutes r_15 >= 17 and gives no full-square Ramsey bound",
        "negative_control": "All-zero T4 coloring contains a monochromatic L and is rejected",
    }
    output = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    if args.output:
        args.output.write_bytes(output)
    print(output.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
