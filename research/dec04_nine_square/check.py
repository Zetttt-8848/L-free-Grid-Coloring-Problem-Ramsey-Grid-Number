"""Independent literal square checks and catalog comparison. Run in this directory."""
import json
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent

def corners(n):
    return [(x,y,d) for d in range(1,n) for x in range(n-d) for y in range(n-d)]

def report(grid):
    n = len(grid)
    assert all(len(r)==n and set(r)<=set("012") for r in grid)
    return Counter(len({grid[x][y],grid[x+d][y],grid[x+d][y+d]}) for x,y,d in corners(n))

def run():
    controls = json.loads((HERE/"witnesses.json").read_bytes())
    assert report(controls["8"]) == {2:140}
    assert report(controls["9"]) == {2:202,3:2}
    data = json.loads((HERE/"catalog.json").read_bytes())
    assert data["budget"]==2 and not data["unknown"] and data["count"]==877248
    mult = {p:n for p,n in data["supports"]}
    assert len(mult)==10 and sum(mult.values())==data["count"]
    java = (HERE/"independent.txt").read_text().splitlines()
    assert mult=={p:int(count) for p,count in (row.split() for row in java[:-1])}
    geometry = corners(9)
    coords = {frozenset(geometry[int(i)] for i in pair.split(",")) for pair in mult}
    adjacent = {frozenset((x+1,y,h) for x,y,h in pair) for pair in coords}
    assert not coords.intersection(adjacent)
    # A width-ten square with only two rainbows would give the same two
    # physical corners in the adjacent 9-squares at offsets (0,0) and (1,0).
    print("side 8: zero; side 9: exactly two; side 10: at least three")
    print("minimum supports:",len(mult)," labeled minimizers:",3*sum(mult.values()))
    print("horizontal neighboring minimizer supports in common:",len(coords.intersection(adjacent)))

if __name__ == "__main__":
    run()
