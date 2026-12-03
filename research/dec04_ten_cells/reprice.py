"""Reprice the same 8,099 cliques and independently rescore the resulting upper bound."""
from pathlib import Path
from itertools import combinations
import gzip,json,sys
import numpy as np

def main(weights,root):
    data=np.load(weights);raw=data['res']
    q=data['charges'].copy()
    offsets=[0]+[sum((137-h)**2 for h in range(1,d)) for d in range(1,137)]
    entries=[]
    for row in gzip.open(root/'research/r3_exact_20261202/upper/consumer/line_cliques.jsonl.gz','rt'):
        f,line,vs,price=json.loads(row);ids=[]
        for a,b in combinations(sorted(vs),2):
            d=b-a;x,y=((a,line),(line-d,a),(a,a-line))[f];ids.append(offsets[d]+(137-d)*x+y)
        a,b=divmod(len(vs),3)
        entries.append([f,3*a*(a-1)//2+b*a,16*price,np.array(ids,np.int32)])
    seed=71;order=list(range(len(entries)))
    J=17807796255558;C=1074011949347*16
    def value(ch,records):
        return J-C+sum(lo*p for _,lo,p,_ in records)-int(np.maximum(raw,ch.max(axis=0)).sum())
    assert value(q,entries)==-2128663830693
    for _ in range(30):
        for i in range(len(order)-1,0,-1):
            seed=(1664525*seed+1013904223)%(2**32)
            j=(seed*(i+1))//(2**32)
            order[i],order[j]=order[j],order[i]
        for i in order:
            f,lo,p,ids=entries[i]
            other=np.maximum(raw[ids],np.maximum(q[(f+1)%3,ids],q[(f+2)%3,ids]))
            diff=max(-p,int(np.partition(other-q[f,ids],lo-1)[lo-1]))
            q[f,ids]+=diff
            entries[i][2]+=diff
    rebuilt=np.zeros_like(q)
    for f,lo,p,ids in entries:
        assert p>=0
        rebuilt[f,ids]+=p
    assert np.array_equal(rebuilt,q)
    print('Coupon restart control: margin numerator',value(rebuilt,entries),'over 16')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
