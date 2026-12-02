"""Independent, standard-library checker for the paper's directed L colorings.

Rows run downwards and columns run rightwards.  The forbidden monochromatic
triple is (r, c), (r + d, c), (r + d, c + d), with integer d > 0 and no wrapping.
This module deliberately imports neither the encoder nor a SAT library.  It
finds same-color vertical pairs and reconstructs the third point directly.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any


ORIENTATION = "paper-lower-left"
SCHEMA_VERSION = 1
_FIELDS = {"schema_version", "n", "k", "orientation", "grid", "provenance"}


def _positive_int(value: Any, name: str) -> int:
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive JSON integer (not a boolean)")
    return value


def _validate_json_value(value: Any, location: str) -> None:
    if value is None or type(value) in (str, bool, int):
        return
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError(f"{location} contains a non-finite number")
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _validate_json_value(item, f"{location}[{index}]")
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(f"{location} contains a non-string object key")
            _validate_json_value(item, f"{location}.{key}")
        return
    raise ValueError(f"{location} contains a value that is not a JSON type")


def _validate_grid(grid: Any, n: int, k: int) -> None:
    _positive_int(n, "n")
    _positive_int(k, "k")
    if type(grid) is not list or len(grid) != n:
        raise ValueError(f"grid must be a JSON array with exactly {n} rows")
    for row_index, row in enumerate(grid):
        if type(row) is not list or len(row) != n:
            raise ValueError(f"grid[{row_index}] must have exactly {n} entries")
        for col_index, color in enumerate(row):
            if type(color) is not int or not 0 <= color < k:
                raise ValueError(
                    f"grid[{row_index}][{col_index}] must be a JSON integer "
                    f"in [0, {k - 1}] (not a boolean)"
                )


def _scan_vertical_pairs(grid: list[list[int]], n: int) -> tuple[list[dict], int]:
    violations: list[dict] = []
    checked_pairs = 0
    for col in range(n):
        for upper in range(n):
            for lower in range(upper + 1, n):
                right = col + lower - upper
                if right >= n:
                    continue
                checked_pairs += 1
                if grid[upper][col] != grid[lower][col]:
                    continue
                color = grid[lower][col]
                if grid[lower][right] == color:
                    violations.append(
                        {
                            "color": color,
                            "cells": [[upper, col], [lower, col], [lower, right]],
                        }
                    )
    return violations, checked_pairs


def check_grid(grid: list[list[int]], n: int, k: int) -> list[dict]:
    """Validate shape/colors, then return every forbidden L (zero-based cells)."""
    _validate_grid(grid, n, k)
    return _scan_vertical_pairs(grid, n)[0]


def validate_witness(data: dict[str, Any]) -> dict[str, Any]:
    """Return a verification report; malformed witness data raises ValueError."""
    if type(data) is not dict:
        raise ValueError("witness must be a JSON object")
    if set(data) != _FIELDS:
        missing = sorted(_FIELDS - set(data))
        extra = sorted(str(key) for key in set(data) - _FIELDS)
        raise ValueError(f"witness fields differ from schema: missing={missing}, extra={extra}")
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ValueError("schema_version must be the JSON integer 1")
    n = _positive_int(data["n"], "n")
    k = _positive_int(data["k"], "k")
    if type(data["orientation"]) is not str or data["orientation"] != ORIENTATION:
        raise ValueError(f"orientation must be exactly {ORIENTATION!r}")
    if type(data["provenance"]) is not dict:
        raise ValueError("provenance must be a JSON object")
    _validate_json_value(data["provenance"], "provenance")
    _validate_grid(data["grid"], n, k)
    violations, checked_pairs = _scan_vertical_pairs(data["grid"], n)
    return {
        "valid": not violations,
        "n": n,
        "k": k,
        "orientation": ORIENTATION,
        "checked_pairs": checked_pairs,
        "violations": violations,
    }


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"invalid JSON numeric constant: {value}")


def load_witness(path: str | Path) -> dict[str, Any]:
    """Read strict JSON and validate the complete schema; retain invalid grids."""
    with Path(path).open("r", encoding="utf-8-sig") as stream:
        data = json.load(stream, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    validate_witness(data)
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path, help="witness JSON file")
    args = parser.parse_args(argv)
    try:
        report = validate_witness(load_witness(args.witness))
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
