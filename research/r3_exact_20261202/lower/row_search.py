"""Exact finite binary CSP on row domains. Run from any directory."""
import argparse
import hashlib
import itertools
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEED = ROOT / "research/coupled_budget_20261108/lower/runs/local71.json"
PAPER = ROOT / ".agents/skills/directed-l-grid-research/assets/paper20.json"

def row_orbit(row, colors):
    m = len(row)
    return sorted({tuple(pi[row[(s + sign*y) % m]] for y in range(m))
                   for pi in itertools.permutations(range(colors))
                   for sign in (-1, 1) for s in range(m)})

def domains(case, selected):
    if case == "impossible":
        return [list(itertools.product(range(2), repeat=5)) for x in selected]
    seed_file, key = (SEED, "grid") if case == "target" else (PAPER, "rows")
    data = json.loads(seed_file.read_bytes())[key]
    if case == "proper":
        return [[tuple(data[x])] for x in selected]
    return [row_orbit(data[x], 3) for x in selected]

def compatibility(words, rows):
    n = len(words[0][0])
    masks = []
    for options in words:
        by_column = [[0, 0, 0] for _ in range(n)]
        for i, word in enumerate(options):
            for y,c in enumerate(word):
                by_column[y][c] |= 1 << i
        masks.append(by_column)
    arcs = {}
    for i, options in enumerate(words):
        for j, target in enumerate(words):
            if i == j:
                continue
            d = abs(rows[j]-rows[i])
            allowed = (1<<len(target))-1
            adjacent = []
            for w in options:
                bad = 0
                if rows[i] < rows[j]:
                    for y in range(n-d):
                        bad |= masks[j][y][w[y]] & masks[j][y+d][w[y]]
                else:
                    for y in range(n-d):
                        if w[y] == w[y+d]:
                            bad |= masks[j][y][w[y]]
                adjacent.append(allowed ^ bad)
            arcs[i,j] = adjacent
    return arcs

def canonical(word):
    renaming = {}
    return tuple(renaming.setdefault(c,len(renaming)) for c in word)

def solve(words, rows, wall_limit, node_limit):
    start = time.monotonic()
    arcs = compatibility(words, rows)
    active = [(1<<len(w))-1 for w in words]
    anchor = len(rows)//2
    if len(words[anchor]) > 1:
        active[anchor] = sum(1<<i for i,w in enumerate(words[anchor]) if w == canonical(w))
    node_count = 0
    chosen = {}
    def visit(live, remaining):
        nonlocal node_count
        node_count += 1
        if node_count > node_limit or time.monotonic()-start > wall_limit:
            raise TimeoutError
        if not remaining:
            return [list(words[i][chosen[i]]) for i in range(len(rows))]
        i = min(remaining, key=lambda i:(live[i].bit_count(),abs(i-anchor),i))
        others = remaining-{i}
        mask = live[i]
        while mask:
            bit = mask & -mask
            mask -= bit
            z = bit.bit_length()-1
            new = live.copy()
            for j in others:
                new[j] &= arcs[i,j][z]
                if new[j]==0:
                    break
            else:
                chosen[i] = z
                solution = visit(new, others)
                if solution is not None:
                    return solution
        return None
    try:
        solution = visit(active,set(range(len(rows))))
        status = "FOUND" if solution is not None else "EXHAUSTED"
    except TimeoutError:
        solution, status = None, "UNDECIDED"
    return {"status":status, "nodes":node_count,"witness":solution,"elapsed":round(time.monotonic()-start,3)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('case',choices=('proper','impossible','target'))
    p.add_argument('--rows',type=int,nargs='+')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--wall',type=float,default=65)
    p.add_argument('--nodes',type=int,default=400000)
    args=p.parse_args()
    n={'proper':20,'impossible':5,'target':21}[args.case]
    rows=sorted(args.rows) if args.rows is not None else list(range(n))
    if len(set(rows))!=len(rows) or not rows or min(rows)<0 or max(rows)>=n:
        raise ValueError("invalid rows")
    words=domains(args.case,rows)
    result=solve(words,rows,args.wall,args.nodes)
    result.update(case=args.case,rows=rows,width=n,domain_sizes=list(map(len,words)),wall_limit=args.wall,node_limit=args.nodes)
    if args.case != 'impossible':
        result['seed_sha256']=hashlib.sha256((SEED if args.case=='target' else PAPER).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(args.case,rows,result['status'],result['nodes'],result['elapsed'])
if __name__=='__main__':
    main()
