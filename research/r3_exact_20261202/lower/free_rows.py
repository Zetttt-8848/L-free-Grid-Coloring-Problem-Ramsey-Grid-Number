"""Exact full-square completion after releasing specified row domains."""
import argparse
import hashlib
import itertools
import json
import time
from pathlib import Path
from row_search import SEED, canonical, compatibility, domains

def partial_extensions(grid,rows,free_rows,inc,limit):
    slots={x*21+y:i*21+y for i,x in enumerate(free_rows) for y in range(21)}
    given={x*21+y:c for x,row in zip(rows,grid) for y,c in enumerate(row)}
    live=[7]*len(slots)
    clauses=[]
    for tri in inc:
        open_indices=[slots[p] for p in tri if p in slots]
        fixed={given[p] for p in tri if p in given}
        if len(fixed)>1:
            continue
        for c in fixed or (0,1,2):
            clauses.append((open_indices,1<<c))
    def search(state):
        limit()
        while True:
            old=state.copy()
            for pos,bit in clauses:
                if any(state[i]&bit==0 for i in pos):
                    continue
                undecided=[i for i in pos if state[i]!=bit]
                if not undecided:
                    return None
                if len(undecided)==1:
                    state[undecided[0]] ^= bit
            if state==old:
                break
        feasible=[i for i,m in enumerate(state) if m.bit_count()>1]
        if not feasible:
            return [m.bit_length()-1 for m in state]
        p=min(feasible,key=lambda i:state[i].bit_count())
        m=state[p]
        while m:
            b=m&-m
            m-=b
            copy=state.copy()
            copy[p]=b
            sol=search(copy)
            if sol is not None:
                return sol
        return None
    vals=search(live)
    return vals

def solve(free_rows, wall, nodes, all_words, all_arcs):
    start=time.monotonic()
    rows=[x for x in range(21) if x not in free_rows]
    words=[all_words[x] for x in rows]
    arcs={(i,j):all_arcs[x,y] for i,x in enumerate(rows) for j,y in enumerate(rows) if i!=j}
    inc=[(x*21+y,(x+d)*21+y,(x+d)*21+y+d) for d in range(1,21)
         for x in range(21-d) for y in range(21-d) if {x,x+d}&set(free_rows)]
    a=len(rows)//2
    active=[(1<<len(opts))-1 for opts in words]
    active[a]=sum(1<<i for i,w in enumerate(words[a]) if canonical(w)==w)
    chosen={}
    counts={"row":0,"extension":0,"cell":0}
    def check():
        if counts["row"]+counts["cell"]>nodes or time.monotonic()-start>=wall:
            raise TimeoutError
    def cell():
        counts["cell"]+=1
        check()
    def search(live,left):
        check()
        counts["row"]+=1
        if not left:
            grid=[words[i][chosen[i]] for i in range(len(rows))]
            counts["extension"]+=1
            sol=partial_extensions(grid,rows,free_rows,inc,cell)
            if sol is None:
                return None
            final=dict(zip(rows,grid))
            for i,x in enumerate(free_rows):
                final[x]=sol[i*21:i*21+21]
            return [final[x] for x in range(21)]
        i=min(left,key=lambda i:(live[i].bit_count(),abs(i-a),i))
        others=left-{i}
        m=live[i]
        while m:
            b=m&-m
            m-=b
            v=b.bit_length()-1
            nxt=live.copy()
            for j in others:
                nxt[j] &= arcs[i,j][v]
                if not nxt[j]:break
            else:
                chosen[i]=v
                sol=search(nxt,others)
                if sol is not None:return sol
        return None
    try:
        witness=search(active,set(range(len(rows))))
        status="FOUND" if witness else "EXHAUSTED"
    except TimeoutError:
        status,witness="UNDECIDED",None
    return dict(free_rows=free_rows,status=status,witness=witness,counts=counts,elapsed=round(time.monotonic()-start,3))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--free',type=int,default=1)
    p.add_argument('--wall',type=float,default=65)
    p.add_argument('--total',type=float,default=180)
    p.add_argument('--nodes',type=int,default=400000)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if not 0<=args.free<=3:raise ValueError("0 to 3 free rows supported")
    t=time.monotonic()
    all_words=domains("target",list(range(21)))
    all_arcs=compatibility(all_words,list(range(21)))
    records=[]
    choices=list(itertools.combinations(range(21),args.free))
    def save():
        args.output.write_text(json.dumps(dict(seed_sha256=hashlib.sha256(SEED.read_bytes()).hexdigest(),rows_per_case=args.free,start=args.start,case_count=len(choices),records=records),indent=2)+'\n')
    for free_rows in choices[args.start:]:
        remaining=args.total+t-time.monotonic()
        if remaining<=0:break
        records.append(solve(free_rows,min(args.wall,remaining),args.nodes,all_words,all_arcs))
        if len(records)%40==0:save()
        if records[-1]['status']=='FOUND':break
    save()
    print(len(records),{s:sum(r["status"]==s for r in records) for s in ('FOUND','UNDECIDED','EXHAUSTED')})
if __name__=='__main__':
    main()
