"""Audit the two stored matrices, including every literal directed L."""
from itertools import combinations
from pathlib import Path
import json


def verify(path, side, palette):
    data = json.loads(path.read_bytes())
    if (data["domain"], data["n"], data["k"]) != ("square", side, palette):
        raise ValueError("Incorrect witness metadata")
    rows = data["rows"]
    if len(rows) != side or any(len(row) != side for row in rows):
        raise ValueError("Incorrect square dimensions")
    if any(c not in "0123456789"[:palette] for row in rows for c in row):
        raise ValueError("Incorrect witness palette")
    checked = 0
    for left, right in combinations(range(side), 2):
        step = right - left
        for y in range(side-step):
            if rows[left][y] == rows[right][y] == rows[right][y+step]:
                raise ValueError((left, right, y))
            checked += 1
    print(f"side={side} colors={palette} checked={checked} monochromatic=0")


root = Path(__file__).resolve().parent
verify(root / "side14.json", 14, 3)
verify(root / "side38.json", 38, 4)
