"""Independent verifier for certificates of necessary diagonal splits in local71.

Each replay maintains a partition of the 441 cells and a graph of known
inequalities between blocks. It imports no code from the generator.
"""
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import json
import lzma

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = ROOT / "research/coupled_budget_20261108/lower/runs/local71.json"
DIGEST = "4bfc729a4d2a06a601a2b3f0f8b17153a4564f821219eab2b49aec7d99462557"


def require(test, message):
    if not test:
        raise ValueError(message)


def read_seed():
    require(sha256(SEED.read_bytes()).hexdigest() == DIGEST, "wrong seed bytes")
    grid = json.loads(SEED.read_bytes())["grid"]
    require(len(grid) == 21 and all(len(row) == 21 for row in grid), "wrong side")
    require(all(type(c) is int and 0 <= c <= 2 for row in grid for c in row),
            "wrong seed palette")
    return grid


def check_steps(grid, fixed, steps):
    n = len(grid)
    size = n * n
    labels = list(range(size))
    members = {p: [p] for p in labels}
    adj = {p: set() for p in labels}

    def merge(left, right):
        if left == right:
            return
        if len(members[right]) > len(members[left]):
            left, right = right, left
        for p in members.pop(right):
            labels[p] = left
            members[left].append(p)
        others = adj.pop(right)
        for v in others:
            if v != right:
                adj[v].discard(right)
                adj[v].add(left)
        adj[left].update((left if v == right else v) for v in others)

    require(all(type(i) is int and 1-n <= i < n for i in fixed), "bad diagonal")
    contradicted = False
    for j, step in enumerate(steps):
        require(not contradicted, "instructions after contradiction")
        op, *ids = step
        require(all(type(p) is int and 0 <= p < size for p in ids), "bad index")
        colors = [labels[p] for p in ids]
        if op == "tie":
            require(len(ids) == 2, "tie arity")
            (x,y), (z,w) = [divmod(p,n) for p in ids]
            require(x-y == z-w and x-y in fixed and grid[x][y] == grid[z][w],
                    "unjustified seed tie")
            merge(*colors)
        elif op == "edge":
            require(len(ids) == 3, "edge arity")
            (x,y), (z,w), (q,r) = [divmod(p,n) for p in ids]
            require(z-x == r-y and r-y > 0 and z == q and w == y,
                    "triple is not an oriented L")
            representatives = set(colors)
            require(len(representatives) < 3, "triple gives no forced inequality")
            if len(representatives) == 1:
                contradicted = True
            else:
                u,v = representatives
                adj[u].add(v)
                adj[v].add(u)
        elif op == "diamond":
            require(len(ids) == 4, "diamond arity")
            a,b,u,v = colors
            require(u != v and v in adj[u] and
                    all(u in adj[p] and v in adj[p] for p in [a,b]),
                    "diamond lacks an inequality premise")
            merge(a,b)
        elif op == "clash":
            require(len(ids) == 2, "clash arity")
            u,v = colors
            require(u == v and u in adj[u], "false contradiction")
            contradicted = True
        else:
            raise ValueError(f"unknown step {op} at {j}")
    require(contradicted, "certificate did not reach a contradiction")


def transversal(edges, budget):
    """Return one hitting set of size <= budget, or None after exhaustively branching."""
    minimal = []
    for edge in sorted(set(map(frozenset,edges)), key=lambda e:(len(e),sorted(e))):
        if not any(prior <= edge for prior in minimal):
            minimal.append(edge)
    nodes = 0

    @lru_cache(None)
    def visit(pending, left):
        nonlocal nodes
        nodes += 1
        if not pending:
            return ()
        if left == 0:
            return None
        first = minimal[pending[0]]
        for d in sorted(first):
            remaining = tuple(i for i in pending if d not in minimal[i])
            suffix = visit(remaining,left-1)
            if suffix is not None:
                return (d,) + suffix
        return None

    witness = visit(tuple(range(len(minimal))), budget)
    return witness, nodes


def inventory(grid):
    # Index by endpoints on the same signed diagonal, then reconstruct
    # the unique horizontal-then-vertical elbow by its coordinates.
    n = len(grid)
    lines = {}
    for x in range(n):
        for y in range(n):
            lines.setdefault(x-y,[]).append((x,y))
    edges = set()
    defects = []
    total = 0
    for line, cells in lines.items():
        for (x,y),(u,v) in combinations(sorted(cells),2):
            total += 1
            if grid[x][y] != grid[u][v]:
                continue
            if grid[u][y] == grid[x][y]:
                defects.append(((x,y),(u,y),(u,v)))
            edges.add(frozenset(((line,grid[x][y]),(u-y,grid[u][y]))))
    graph = {}
    for a,b in (tuple(e) for e in edges):
        graph.setdefault(a,set()).add(b)
        graph.setdefault(b,set()).add(a)
    cliques = set()
    for a in graph:
        for b,c,d in combinations(graph[a],3):
            if b in graph[c] and c in graph[d] and b in graph[d]:
                cliques.add(tuple(sorted((a,b,c,d))))
    return total, defects, edges, cliques


def self_test():
    # Both branch and merge assumptions are checked independently of seed data.
    for edges, cap, possible in [([{1,2},{3}],1,False),([{1,2},{3}],2,True),
                                 ([set()],2,False),([],0,True)]:
        w,_ = transversal(edges,cap)
        require((w is not None) == possible, "hitting-set regression")
    g = [[0, 0], [0, 0]]
    invalid = [
        ([], [["tie",0,3]]),
        ([0], [["tie",0,1]]),
        ([0], [["tie",0,3],["edge",0,1,3]]),
        ([0], [["tie",0,3],["edge",0,2,3],["clash",0,2]]),
        ([], [["diamond",0,1,2,3]]),
        ([], [["edge",0,2,3]]),
        ([], []),
    ]
    for fixed,steps in invalid:
        try:
            check_steps(g,fixed,steps)
        except ValueError:
            pass
        else:
            raise ValueError("invalid proof accepted in negative control")
    total,defects,edges,cliques = inventory(read_seed())
    require(total == 2870 and defects == [((14,6),(17,6),(17,9))], "seed defect")
    require(len(edges)==739 and len(cliques)==16, "seed graph regression")
    return {"host_Ls":total, "defects":defects, "forced_graph_edges":len(edges),
            "four_cliques":len(cliques)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, nargs="?")
    args = parser.parse_args()
    certificate = args.certificate
    if certificate is None:
        certificate = HERE / "discovery.json"
        if not certificate.exists():
            certificate = HERE / "discovery.json.xz"
    payload = certificate.read_bytes()
    raw = lzma.decompress(payload) if certificate.suffix==".xz" else payload
    doc = json.loads(raw)
    seed = read_seed()
    report = self_test()
    _, _, _, cliques = inventory(seed)
    require(cliques == {tuple(map(tuple,q)) for q in doc["cliques"]}, "wrong four-clique list")
    paper = json.loads((ROOT/".agents/skills/directed-l-grid-research/assets/paper20.json").read_bytes())["rows"]
    count, defects, _, reservoir = inventory(paper)
    require(count == 2470 and not defects and not reservoir and doc["control20_cliques"] == 0,
            "archived proper control failed")
    fixed_sets = []
    for i, core in enumerate(doc["cores"]):
        try:
            check_steps(seed, core["fixed"], core["steps"])
        except ValueError as exc:
            raise ValueError(f"Rejected core {i}: {exc}") from exc
        fixed_sets.append(set(core["fixed"]))
    closed = []
    nodes_checked = 0
    for level in doc["levels"]:
        budget = level["budget"]
        require(type(budget) is int and 0 <= budget <= 41, "invalid split budget")
        if level["status"] != "CLOSED":
            continue
        manifest = {}
        for key, ci in level["nodes"].items():
            keylines = [] if key == "" else list(map(int,key.split(",")))
            require(len(set(keylines)) == len(keylines), "repeated line")
            b = frozenset(keylines)
            require(len(b) <= budget and all(-20 <= i <= 20 for i in b), "illegal node")
            require(type(ci) is int and 0 <= ci < len(fixed_sets), "illegal core")
            require(b.isdisjoint(fixed_sets[ci]), "node fixes a released line")
            manifest[b] = ci
        require(frozenset() in manifest, "missing root")
        for b, ci in manifest.items():
            if len(b) < budget:
                require(all(b.union([d]) in manifest for d in fixed_sets[ci]),
                        "missing child branch")
        nodes_checked += len(manifest)
        closed.append(budget)
    require(closed, "no closed level")
    largest = max(closed)
    alternative, nodes = transversal(fixed_sets, largest)
    require(alternative is None, "independent transversal test found a coverage gap")
    # The hitting-set bound is exact for these clauses only if a witness of
    # the specified size hits all cores. Such a witness need not be a repair.
    first_survivor, search_nodes = transversal(fixed_sets, largest+1)
    if first_survivor is not None:
        require(len(set(first_survivor))<=largest+1 and
                all(set(first_survivor) & core for core in fixed_sets), "invalid transversal")
    report.update(status="PASS", seed_sha256=DIGEST, certificate_sha256=sha256(raw).hexdigest(),
                  cores=len(fixed_sets),
                  closed_budgets=closed, covering_nodes=nodes_checked,
                  transversal_search_nodes=nodes, split_diagonals_lower_bound=largest+1,
                  one_transversal_at_lower_bound=first_survivor,
                  next_transversal_search_nodes=search_nodes, numerical_R3_change=False)
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
