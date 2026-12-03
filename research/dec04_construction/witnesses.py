"""Generate the literal positive witnesses from their residue specifications."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def emit(filename, n, k, color):
    rows = ["".join(str(color(x, y)) for y in range(n)) for x in range(n)]
    data = dict(domain="square", n=n, k=k, rows=rows)
    (OUT / filename).write_bytes((json.dumps(data, indent=2) + "\n").encode("ascii"))


word = [1, 2, 1, 1, 3, 2, 3, 3, 2, 3, 1, 1, 2, 2, 2, 1, 1, 3, 2, 3, 3, 2, 3, 1, 1, 2]
emit("side14.json", 14, 3, lambda x, y: word[(x + 3*y) % 26] - 1)

logs = {pow(2, i, 37): i % 4 for i in range(36)}
if len(logs) != 36:
    raise ValueError("Base 2 must generate the multiplicative group modulo 37")


def four_color(x, y):
    residue = (x+y) % 37
    if residue:
        return logs[residue]
    return (x+y) // 37


emit("side38.json", 38, 4, four_color)
