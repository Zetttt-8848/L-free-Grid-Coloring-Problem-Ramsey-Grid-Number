"""Verify every saved residual equality charge without using the packing or cap code."""
import gzip, hashlib, json, sys
from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
def check(path):
    n=137
    raw=np.load(path)
    capdata=json.loads((HERE/'caps137.json').read_text())
    target=json.loads((HERE/'lines137.json').read_text())
    assert hashlib.sha256(raw.astype('<i8').tobytes()).hexdigest()==capdata['input_load_sha256']
    bounds=[0]
    for step in range(1,n):bounds.append(bounds[-1]+(n-step)**2)
    def index(x,y,d):
        if not(1<=d<n and 0<=x<n-d and 0<=y<n-d):
            raise ValueError('coupon refers to an escaping L')
        return bounds[d-1]+x*(n-d)+y
    residual=raw.copy()
    cap_cost=0
    for bx,by,m,price in capdata['prices']:
        last=n+1-m
        assert 0<=bx<=last and 0<=by<=last and price>=0 and bx+by<=last
        for ox,oy in {(bx,by),(last-by,last-bx)}:
            cap_cost+=price*(m*(m-1)//2-(m-1)+(m-1)//3)
            for d in range(1,m-1):
                for x in range(m-1-d):
                    start=index(ox+x,oy,d)
                    residual[start:start+x+1]-=price
    residual=np.maximum(residual,0)
    assert cap_cost+int(residual.sum())==capdata['V']
    spent=np.zeros((3,len(residual)),dtype=np.int64)
    totals=[0,0,0];size_hist=Counter();lines=0
    with gzip.open(HERE/'line_cliques.jsonl.gz','rt',encoding='utf-8') as f:
        for line in f:
            family,l,vertices,p=json.loads(line);verts=sorted(vertices);k=len(verts)
            assert k>=4 and len(set(verts))==k and p>0 and 0<=family<3
            for a,b in combinations(verts,2):
                d=b-a
                if family==0: x,y=a,l
                elif family==1: x,y=l-d,a
                else: x,y=a,a-l
                idx=index(x,y,d);spent[family,idx]+=p
            # Direct minimization over all palette cardinalities.
            opt=min(sum(t*(t-1)//2 for t in (a,b,k-a-b)) for a in range(k+1) for b in range(k-a+1))
            totals[family]+=opt*p
            size_hist[k]+=1;lines+=1
    assert np.all(spent<=residual[None,:])
    assert totals==target['savings_horizontal_vertical_diagonal'] and lines==target['weighted_cliques']
    ceiling=capdata['V']-sum(totals)
    assert ceiling==target['ceiling_after'] and capdata['J']-ceiling==target['margin']
    return {'status':'PASS','certificates':lines,'sizes':dict(sorted(size_hist.items())),
            'joint_saving':sum(totals),'remaining_deficit':ceiling-capdata['J']}
if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),indent=2))
