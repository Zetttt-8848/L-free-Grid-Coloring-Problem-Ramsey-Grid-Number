"""Three-color solver for a released-diagonal mask with finite replay evidence."""
import argparse
import json
from itertools import combinations
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RELEASE = {-5,-4,-3,-2,-1,0,1,6,8}
SEED = ROOT / "research/coupled_budget_20261108/lower/runs/local71.json"


def instance(board, release, full):
    n = len(board)
    ids = {}
    cells = []
    for x,row in enumerate(board):
        for y,c in enumerate(row):
            key = (x,y,None) if x-y in release else (x-y,c)
            cells.append(ids.setdefault(key,len(ids)))
    constraints = set()
    for y in range(n):
        for x,z in combinations(range(n),2):
            d = z-x
            if y+d >= n: continue
            group = {cells[x*n+y],cells[z*n+y],cells[z*n+y+d]}
            if full or len(group)<=2:
                constraints.add(tuple(sorted(group)))
    return cells, sorted(constraints)


def solve(size, constraints, stop):
    clauses = [c for c in constraints]
    used = sorted(set(v for e in clauses for v in e))
    incident = [[] for _ in range(size)]
    for k,e in enumerate(clauses):
        for v in e: incident[v].append(k)
    nodes = 0

    def dfs(dom, pending):
        nonlocal nodes
        nodes += 1
        if nodes%320 == 0 and time.monotonic()>stop: raise TimeoutError
        while pending:
            k = pending.pop()
            edge=clauses[k]
            vals=[dom[i] for i in edge]
            # Singleton color c shared by all minus one forces deletion on that one.
            for c in (1,2,4):
                if not all(v & c for v in vals): continue
                left=[i for i in edge if dom[i]!=c]
                if not left: return None,-1
                if len(left)==1:
                    i=left[0]; dom[i] &= ~c
                    pending.extend(incident[i])
        options=[i for i in used if dom[i].bit_count() > 1]
        if not options: return [v.bit_length()-1 for v in dom],None
        p=min(options,key=lambda i:(dom[i].bit_count(),-len(incident[i]),i))
        trace=[p]
        for c in (1,2,4):
            if dom[p]&c:
                nxt=dom.copy();nxt[p]=c
                pos,neg=dfs(nxt,incident[p].copy())
                if pos is not None:return pos,None
                trace.append([c,neg])
        return None,trace
    started=time.monotonic()
    try: model,trace=dfs([7]*size,list(range(len(clauses))))
    except TimeoutError: return dict(status="UNDECIDED",nodes=nodes)
    return dict(status="SAT" if model is not None else "UNSAT",model=model,trace=trace,
                nodes=nodes,seconds=round(time.monotonic()-started,3))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'results.json')
    p.add_argument('--seconds',type=int,default=60)
    a=p.parse_args()
    stop=time.monotonic()+a.seconds
    if solve(4,list(combinations(range(4),2)),stop)['status']!='UNSAT': raise ValueError("K4 control")
    if solve(4,[],stop)['status']!='SAT': raise ValueError("empty control")
    g=json.loads(SEED.read_bytes())['grid']
    result={"release":sorted(RELEASE),"modes":{}}
    for name in ("graph","full"):
        ids,clauses=instance(g,RELEASE,name=='full')
        trial=solve(max(ids)+1,clauses,stop)
        if trial.get('model') is not None:
            col=trial.pop('model')
            trial['grid']=[[col[ids[21*x+y]] for y in range(21)] for x in range(21)]
        result["modes"][name]=trial
        a.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
        print(name,trial['status'],trial['nodes'],flush=True)
        if trial['status']!='SAT':break
if __name__=='__main__':main()
