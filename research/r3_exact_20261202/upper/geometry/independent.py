"""Independent checks for both preliminary shell counts and DFS reference controls."""
import itertools
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
def check(test):
    if not test:raise ValueError('independent check failed')

def main():
    cells=[(x,y) for x in range(1,14) for y in range(x)]
    # Form physical Ls from common-column tips rather than base/step iteration.
    triples=[]
    for x in range(1,14):
        for y,z in itertools.combinations(range(x),2):
            p=(x-z+y,y)
            if p in cells:triples.append((p,(x,y),(x,z)))
    triples.sort(key=lambda t:(t[0],t[1]))
    lookup={frozenset(t):i for i,t in enumerate(triples)}
    templates=[]
    for x,y in cells:
        for d in range(1,7):
            p=(x,y); q=(x+d,y); r=(x+d,y+d)
            s=(x+2*d,y); t=(x+2*d,y+d); u=(x+2*d,y+2*d)
            if all(v in cells for v in (p,q,r,s,t,u)):
                templates.append(sorted(lookup[frozenset(ls)] for ls in [(p,q,r),(p,s,u),(q,s,t),(r,t,u)]))
    recorded=json.loads((HERE/'stars.json').read_text())
    check(sorted(templates)==recorded['templates_lex'])
    seed_path=HERE.parents[2]/'kimi_r3_r4_20261201_round4/results/support_candidate.json'
    seed=set(json.loads(seed_path.read_text())['selected_l_indices'])
    check(seed==set(map(int,(HERE/'seed.txt').read_text().split())))
    positions={s:[] for s in (10,11,12,13)}
    for n,lis in positions.items():
        for dx in range(15-n):
            for dy in range(dx+1):
                within={(dx+i,dy+j) for i in range(1,n) for j in range(i)}
                lis.append({i for i,t in enumerate(triples) if all(v in within for v in t)})
    pairs=[(None,None)]+[(i,j) for i in sorted(seed) for j in range(364) if j not in seed]
    rows=[]
    for i,j in pairs:
        s=seed if i is None else (seed-{i})|{j}
        if any(len(s&f)!=13 for f in positions[13]):continue
        if len(set.intersection(s,*positions[13]))!=7:continue
        if any(len(s&f)<7 for f in positions[11]) or any(len(s&f)<10 for f in positions[12]):continue
        v=sorted(t for t in templates if len(set(t)&s)==3)
        rows.append([i,j,v[0] if v else None])
    check(rows==recorded['eligible_swaps_and_first_obstruction'])
    # Independent unrestricted brute force on T5 for a noncontiguous free set.
    small=[(x,y) for x in range(1,5) for y in range(x)]
    edges=[(small.index((x,y)),small.index((x+d,y)),small.index((x+d,y+d))) for x,y in small for d in range(1,5-x)]
    hist=Counter()
    for w in itertools.product(range(3),repeat=10):
        kinds=[len({w[a],w[b],w[c]}) for a,b,c in edges]
        if min(kinds)>=2:
            hist[sum(k==3 for i,k in enumerate(kinds) if i not in (1,4,7))]+=1
    for budget in (0,1,2,7):
        expected=sum(v for k,v in hist.items() if k<=budget)//6
        for binary in sys.argv[1:]:
            r=json.loads(subprocess.run([binary,'5',str(budget),'1000000'],input='1 4 7',text=True,capture_output=True,check=True).stdout)
            check(r['complete'] and r['leaves']==expected)
    print('PASS: 161 literal geometric templates, 834 neighborhood exclusions, exhaustive T5 controls; exact-count solvers checked:',len(sys.argv)-1)
if __name__=='__main__':main()
