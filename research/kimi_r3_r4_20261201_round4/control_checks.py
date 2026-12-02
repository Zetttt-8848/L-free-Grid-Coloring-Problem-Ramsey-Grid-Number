#!/usr/bin/env python3
"""Positive and negative controls for the independent coordinate checker."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

from verify_coloring import cells, check_word, directed_ls, facet_membership


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "research/boundary_certificates_20261115/triangle_literal_examples.json"
OUTPUT = Path(__file__).resolve().parent / "results/control_checks.json"


def require(condition: bool, message: str) -> None:
    """Keep validation active when Python is run with -O."""
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    source_bytes = SOURCE.read_bytes()
    rows = json.loads(source_bytes)
    word = "".join(rows["14"])
    known = check_word(word)
    require(known["proper"], "archived proper-word control failed")
    require(known["counts"] == {
        "t": 17, "n0": 0, "n1": 1, "n2": 0, "n3": 16,
        "t0": 16, "t1": 17, "t2": 16, "v0": 0, "v1": 0, "v2": 0,
    }, "archived count control failed")
    require(known["extreme_l_bichromatic"], "extreme-L control failed")
    require(not known["equality_predicate"], "known 17-rainbow word was misclassified")

    monochrome = check_word("0" * 91)
    require(not monochrome["proper"], "monochrome word was not rejected")
    require(len(monochrome["monochromatic_l_indices"]) == 364, "monochrome L census failed")
    require(not monochrome["equality_predicate"], "monochrome word satisfied the target")

    corners = directed_ls()
    memberships = [facet_membership(corner) for corner in corners]
    geometry = {
        "cell_count": len(cells()),
        "host_l_count": len(corners),
        "facet_l_counts": [sum(flags[i] for flags in memberships) for i in range(3)],
        "host_multiplicities": [sum(sum(flags) == j for flags in memberships) for j in range(4)],
        "central_l_count": sum(all(flags) for flags in memberships),
    }
    require(geometry == {
        "cell_count": 91,
        "host_l_count": 364,
        "facet_l_counts": [286, 286, 286],
        "host_multiplicities": [1, 33, 165, 165],
        "central_l_count": 165,
    }, "literal geometry control failed")

    for invalid in ("", "0" * 90, "0" * 90 + "3"):
        try:
            check_word(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input was not rejected")

    output = {
        "schema": "lgrid-round4-controls-v1",
        "status": "PASS",
        "python_version": sys.version,
        "platform": platform.platform(),
        "source": str(SOURCE.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "geometry": geometry,
        "known_17_rainbow_control": {
            "word": word,
            "proper": known["proper"],
            "counts": known["counts"],
            "extreme_l_bichromatic": known["extreme_l_bichromatic"],
            "equality_predicate": known["equality_predicate"],
            "count_identity_residual": known["count_identity_residual"],
            "facet_incidence_residuals": known["facet_incidence_residuals"],
            "exclusion_identity_residuals": known["exclusion_identity_residuals"],
        },
        "monochrome_negative_control": {
            "proper": monochrome["proper"],
            "monochromatic_l_count": len(monochrome["monochromatic_l_indices"]),
            "equality_predicate": monochrome["equality_predicate"],
        },
        "invalid_inputs_rejected": ["empty", "90_cells", "invalid_color"],
        "equality_witness_found": False,
        "note": "These controls validate coordinates and rejection behavior only; they do not decide the equality predicate.",
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
