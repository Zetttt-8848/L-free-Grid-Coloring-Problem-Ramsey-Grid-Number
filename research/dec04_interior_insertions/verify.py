"""Check insertion obstructions against literal grid triples. Python 3 standard library."""
import base64
import itertools
import json
import lzma
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def grid_edges(n):
    for bend_x in range(n):
        for bend_y in range(n):
            for step in range(1, min(bend_x, n - 1 - bend_y) + 1):
                yield ((bend_x - step) * n + bend_y, bend_x * n + bend_y,
                       bend_x * n + bend_y + step)


edges = list(grid_edges(21))
incident = [[] for _ in range(441)]
for edge_id, edge in enumerate(edges):
    for cell in edge:
        incident[cell].append(edge_id)
rows = load("paper20.json")["rows"]
source = list(itertools.chain.from_iterable(rows))
assert len(rows) == 20 and all(len(row) == 20 for row in rows)
assert set(source) == {0, 1, 2}
assert len(list(grid_edges(20))) == 2470 and len(edges) == 2870
assert not any(source[a] == source[b] == source[c] for a, b, c in grid_edges(20))


def closure(domain, active):
    """Trigger each constraint upon learning a singleton. No search here."""
    while active:
        p = active.pop()
        for edge_id in incident[p]:
            edge = edges[edge_id]
            for i in range(3):
                a, b, c = edge[i], edge[(i + 1) % 3], edge[(i + 2) % 3]
                if p != a and p != b:
                    continue
                if domain[a] != domain[b] or domain[a] not in (1, 2, 4):
                    continue
                if domain[c] & domain[a]:
                    domain[c] ^= domain[a]
                    if not domain[c]:
                        return False
                    if domain[c] in (1, 2, 4):
                        active.append(c)
    return True


def branch(domain, shell):
    """The difficult corner placement needs only the inserted shell variables."""
    unresolved = []
    for edge in edges:
        if any(domain[c] == 7 and c not in shell for c in edge):
            continue
        overlap = domain[edge[0]] & domain[edge[1]] & domain[edge[2]]
        if overlap:
            unresolved.extend(c for c in edge if c in shell and domain[c].bit_count() > 1)
    if not unresolved:
        return True
    p = min(set(unresolved), key=lambda c: (domain[c].bit_count(), -unresolved.count(c), c))
    for color in (1, 2, 4):
        if color & domain[p]:
            next_domain = domain[:]
            next_domain[p] = color
            if closure(next_domain, [p]) and branch(next_domain, shell):
                return True
    return False


def check_supports(row, col, supports):
    occupied = set()
    shell = {21*x+y for x in range(21) for y in range(21) if x == row or y == col}
    for core in supports:
        assert core and len(core) == len(set(core))
        assert all(0 <= i < 400 for i in core)
        assert not occupied.intersection(core)
        occupied.update(core)
        if len(core) == 3:
            labels = [source[i] for i in core]
            coords = sorted((x+(x>=row), y+(y>=col)) for x, y in map(lambda i: divmod(i,20),core))
            (x,y),(u,v),(t,w)=coords
            if labels.count(labels[0])==3 and u==t and y==v and u-x==w-y>0:
                continue
        domain = [7] * 441
        active = []
        for i in core:
            assert 0 <= i < 400
            x, y = divmod(i, 20)
            p = (x + (x >= row)) * 21 + y + (y >= col)
            domain[p] = 1 << source[i]
            active.append(p)
        if closure(domain, active):
            assert (row,col) == (20,0)
            assert not branch(domain,shell)
    return len(supports)


def main():
    assert __debug__
    records = json.loads(lzma.decompress(base64.b64decode((ROOT/"supports.xz.b64").read_bytes())))
    assert [(r["row"],r["col"]) for r in records] == list(itertools.product(range(21), repeat=2))
    caps = {}
    for r in records:
        key = r["row"],r["col"]
        supports = r["packing"]
        if key == (20,0):
            assert not supports
            supports = load("boundary.json")
        caps[key] = check_supports(*key,supports)
    groups = {
        "all":set(caps),
        "any_interior":{p for p in caps if 0 < p[0] < 20 or 0 < p[1] < 20},
        "both_interior":{p for p in caps if 0 < p[0] < 20 and 0 < p[1] < 20},
    }
    result = {name:{"placements":len(ps),"minimum":min(caps[p] for p in ps),
                    "maximum":max(caps[p] for p in ps)} for name,ps in groups.items()}
    result["disjoint_obstructions"] = sum(caps.values())
    print(json.dumps(result,sort_keys=True))
    for filename in ("search.json","search2.json","search3.json"):
        run = load(filename)
        witness = run["witness"]
        board = witness["rows"]
        assert len(board)==21 and all(len(row)==21 and set(row)<=set(range(3)) for row in board)
        labels = list(itertools.chain.from_iterable(board))
        defects = sum(labels[a]==labels[b]==labels[c] for a,b,c in edges)
        assert defects==run["best"]
        assert len(run["finished"])==run["repeats"] and min(t["minimum"] for t in run["finished"])==defects
        print(filename, run["repeats"], "unrestricted runs; literal minimum defects", defects)
        if filename == "search3.json":
            other = json.loads((ROOT.parent / "dec04_signature_ball/local71.json").read_text())["grid"]
            distance = min(
                sum(board[x][y] != palette[other[20-y][20-x] if rev else other[x][y]]
                    for x in range(21) for y in range(21))
                for palette in itertools.permutations(range(3)) for rev in (False,True)
            )
            assert distance == 257
            positions = [(b//21,c%21,c%21-b%21) for a,b,c in edges if labels[a]==labels[b]==labels[c]]
            assert sorted(positions) == [(7,1,1),(17,10,6)]
            print("Best board: 2 defects; minimum distance from the 12 specified local71 images", distance)


if __name__ == "__main__":
    main()
