#!/usr/bin/env python3
"""Complete six-cell proof for the one saved fixed-support contradiction.

No solver and no production code are used. All 3^6 color assignments to the
literal six-cell core are enumerated, including monochrome assignments.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


PACKAGE = Path(__file__).resolve().parent
RESULTS = PACKAGE / "results"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def host_ls() -> list[tuple[tuple[int, int], ...]]:
    points = {(x, y) for x in range(1, 14) for y in range(x)}
    result = []
    for x, y in sorted(points):
        for d in range(1, 14):
            corner = ((x, y), (x + d, y), (x + d, y + d))
            if all(p in points for p in corner):
                result.append(corner)
    return result


def verify_core(selected_indices: list[int]) -> dict:
    p = (10, 0)
    q = (11, 0)
    r = (11, 1)
    s = (12, 0)
    t = (12, 1)
    u = (12, 2)
    core_cells = (p, q, r, s, t, u)
    required_rainbows = {
        300: (p, q, r),
        301: (p, s, u),
        330: (q, s, t),
    }
    required_bichromatic = {332: (r, t, u)}
    corners = host_ls()
    require(len(corners) == 364, "host L census failed")
    for index, corner in {**required_rainbows, **required_bichromatic}.items():
        require(corners[index] == corner, f"literal core index mismatch at {index}")
    selected = set(selected_indices)
    require(len(selected) == len(selected_indices), "duplicate support indices")
    require(all(index in selected for index in required_rainbows), "core rainbow not selected")
    require(all(index not in selected for index in required_bichromatic), "core bichromatic L selected")

    satisfying_first_three = []
    satisfying_all_four = []
    proper_satisfying_all_four = []
    for assignment in itertools.product(range(3), repeat=6):
        color = dict(zip(core_cells, assignment))
        first_three = all(
            len({color[cell] for cell in corner}) == 3
            for corner in required_rainbows.values()
        )
        fourth_two = all(
            len({color[cell] for cell in corner}) == 2
            for corner in required_bichromatic.values()
        )
        if first_three:
            satisfying_first_three.append("".join(map(str, assignment)))
        if first_three and fourth_two:
            satisfying_all_four.append("".join(map(str, assignment)))
        if first_three and fourth_two:
            # This separate literal check deliberately mirrors the full
            # properness definition on all four core Ls.
            if all(
                len({color[cell] for cell in corner}) > 1
                for corner in (*required_rainbows.values(), *required_bichromatic.values())
            ):
                proper_satisfying_all_four.append("".join(map(str, assignment)))
    expected_patterns = {
        "".join(map(str, (a, b, c, c, a, b)))
        for a, b, c in itertools.permutations(range(3))
    }
    require(len(satisfying_first_three) == 6, "unexpected first-three count")
    require(set(satisfying_first_three) == expected_patterns, "forced pattern mismatch")
    require(not satisfying_all_four, "a core completion exists")
    require(not proper_satisfying_all_four, "a proper core completion exists")
    return {
        "schema": "lgrid-round4-fixed-support-core-v1",
        "status": "PROVED_FINITE_CORE",
        "core_cells": core_cells,
        "cell_order": ["p", "q", "r", "s", "t", "u"],
        "required_rainbows": required_rainbows,
        "required_bichromatic": required_bichromatic,
        "assignments_enumerated": 729,
        "assignments_satisfying_first_three": 6,
        "forced_patterns": sorted(satisfying_first_three),
        "symbolic_forced_pattern": "(A,B,C,C,A,B) up to color permutation",
        "assignments_satisfying_all_four": len(satisfying_all_four),
        "proper_assignments_satisfying_all_four": len(proper_satisfying_all_four),
        "fixed_support_has_proper_coloring": False,
        "scope": "Only the saved fixed support; other supports and the full equality type are not decided.",
        "support_sha256": hashlib.sha256(
            json.dumps(sorted(selected), separators=(",", ":")).encode("ascii")
        ).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--support", type=Path,
        default=RESULTS / "support_candidate.json",
    )
    parser.add_argument(
        "--output", type=Path,
        default=RESULTS / "fixed_support_core.json",
    )
    args = parser.parse_args()
    payload = json.loads(args.support.read_text(encoding="utf-8"))
    require(isinstance(payload, dict) and isinstance(payload.get("selected_l_indices"), list),
            "support JSON needs selected_l_indices")
    result = verify_core(payload["selected_l_indices"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
