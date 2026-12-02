"""Search Hamming balls for a proper square or a new unique physical defect."""
import argparse
from pathlib import Path
import json
import time
import sys

BASE = Path(__file__).resolve().parents[3]
INPUT = BASE / "research/coupled_budget_20261108/lower/runs/local71.json"

def search(rows, radius, node_cap, seconds):
    n = len(rows)
    colors = [v for row in rows for v in row]
    assert len(colors)==n*n and set(colors)<=set(range(3))
    edges = [(x*n+y, (x+d)*n+y, (x+d)*n+y+d) for d in range(1,n)
             for x in range(n-d) for y in range(n-d)]
    incident = [[] for _ in colors]
    for i,e in enumerate(edges):
        for p in e:
            incident[p].append(i)
    def mono(i):
        a,b,c=edges[i]
        return colors[a]==colors[b]==colors[c]
    bad = {i for i in range(len(edges)) if mono(i)}
    if len(bad)!=1:
        raise ValueError("expected one monochromatic L")
    original=next(iter(bad))
    changed=set()
    calls=0
    deadline=time.monotonic()+seconds
    def visit(keep):
        nonlocal calls
        calls+=1
        if calls>node_cap or (calls%128==0 and time.monotonic()>=deadline):
            raise TimeoutError
        # A temporarily reserved L need not remain bad later.
        if len(bad)<=1 and original not in bad:
            return [colors[i*n:(i+1)*n] for i in range(n)]
        pending=bad-{keep}
        if len(changed)==radius or not pending:
            return None
        # Most constrained first, then deterministic physical index.
        edge=min(pending,key=lambda i:(sum(p not in changed for p in edges[i]),i))
        for p in edges[edge]:
            if p in changed:
                continue
            changed.add(p)
            old=colors[p]
            touched=incident[p]
            for v in range(3):
                if v==old:
                    continue
                colors[p]=v
                for i in touched:
                    if mono(i): bad.add(i)
                    else: bad.discard(i)
                sol=visit(keep)
                if sol is not None: return sol
            colors[p]=old
            for i in touched:
                if mono(i): bad.add(i)
                else: bad.discard(i)
            changed.remove(p)
        if keep is None and edge!=original:
            return visit(edge)
        return None
    try:
        sol=visit(None)
    except TimeoutError:
        return {"status":"CUTOFF","calls":calls,"radius":radius}
    return {"status":"WITNESS" if sol else "EXHAUSTED","grid":sol,"calls":calls,"radius":radius}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,default=INPUT)
    ap.add_argument('--maximum',type=int,default=4);ap.add_argument('--minimum',type=int,default=1)
    ap.add_argument('--node-cap',type=int,default=150000)
    ap.add_argument('--seconds',type=int,default=45)
    a=ap.parse_args()
    doc=json.loads(a.input.read_text())
    grid=doc['grid'] if isinstance(doc,dict) else doc[-1]['grid']
    results=[]
    deadline=time.monotonic()+a.seconds
    for r in range(a.minimum,a.maximum+1):
        row=search(grid,r,a.node_cap,max(0,deadline-time.monotonic()))
        results.append(row)
        if row['status']!='EXHAUSTED':break
    json.dump(results,sys.stdout,indent=1);print()
if __name__=='__main__':main()
