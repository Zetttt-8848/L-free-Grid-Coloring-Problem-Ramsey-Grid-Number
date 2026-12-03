"""Check Hamming orbit separation, the exact count, and accepted independent replays."""
import hashlib
import itertools
import json
import math
from pathlib import Path


here = Path(__file__).resolve().parent
names = ("search", "search2", "search3")
seeds = [json.loads((here.parent / "dec04_interior_insertions" / (s+".json")).read_text())["witness"]["rows"]
         for s in names]
centers = []
for seed_id, rows in enumerate(seeds):
    for reflect in (False, True):
        for perm in itertools.permutations(range(3)):
            centers.append(bytes(
                perm[rows[20-y][20-x] if reflect else rows[x][y]]
                for x in range(21) for y in range(21)
            ))
assert len(centers) == len(set(centers)) == 36
distances = [sum(a != b for a, b in zip(first,second)) for first,second in itertools.combinations(centers,2)]
assert len(distances) == 630 and min(distances) == 171
edges = [(21*x+y,21*(x+d)+y,21*(x+d)+y+d) for d in range(1,21) for x in range(21-d) for y in range(21-d)]
assert len(edges) == 2870
for i,c in enumerate(centers):
    assert sum(c[a] == c[b] == c[t] for a,b,t in edges) == (2 if i >=24 else 3)
for basename in ("search-direct", "search2-direct", "direct32", "search-independent", "search2-independent", "independent32"):
    log = json.loads((here / (basename+".json")).read_text())
    assert log["status"] == "EXHAUSTED" and log["depth"] == 32
size = 36 * sum(math.comb(441,k) * 2**k for k in range(33))
print("distinct centers",len(centers),"minimum pair distance",min(distances))
print("disjoint radius-32 balls, total ternary boards",size)
