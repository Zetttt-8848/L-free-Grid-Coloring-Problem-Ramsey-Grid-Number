from fractions import Fraction as F
from math import lcm
from itertools import accumulate
import json
def charged_blocks(data,filters,B,g):
    """Integer lower floors of the piecewise-linear coverage deficit envelope."""
    b=B//4
    G=[[int(F(x)*1048576) for x in row.split(',') for _ in range(4)] for row in data['table_ascii']['G'].splitlines()]
    pi=[F(x) for x in data['table_ascii']['p'].splitlines()[0].split(',')]
    pd=lcm(*(v.denominator for v in pi)); gd=4*20*1048576; hd=2*1000000*gd
    denominator=pd*gd*hd
    total=0
    for direction,kernel in zip((1,-1),json.loads(filters.read_text())):
        n=len(kernel); coverage=[0]*n
        for coeff,prob in zip(G,pi):
            w=coeff[::direction]
            row=[sum(x*kernel[t-i] for i,x in enumerate(w[:t+1])) for t in range(n)]+[hd]*len(w)
            weight=int(prob*pd)
            for j in range(n):
                coverage[j]+=weight*sum(x*y for x,y in zip(w,row[j:]))
        deltas=[max(0,(denominator-x)*1000000//denominator) for x in coverage]+[0]
        for lo in range(0,n*b-g+1,g):
            hi=lo+g-1
            total+=min(deltas[lo//b:hi//b+2])
    return F(total,1000000)

def overlap(C,cap,g):
    agg=[0,*accumulate(cap)]
    tcap=cap[g]
    source=[min(tcap,max(0,g-k*tcap)) for k in range(4)]
    fringes=agg[g]+sum(x*(x-1)//2 for x in source)
    saved=0
    for t in range(g,len(C)):
        m=t-g+1
        q=cap[m]
        target=[min(q,max(0,m-k*q)) for k in range(4)]
        bound=fringes+sum(a*b for a,b in zip(source,target))
        saved+=(C[t]-(C[t+1] if t+1<len(C) else 0))*max(0,g*cap[t]-bound)
    return F(saved,sum(C[1:]))
