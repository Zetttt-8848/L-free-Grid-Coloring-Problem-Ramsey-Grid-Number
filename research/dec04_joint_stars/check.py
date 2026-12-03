"""Compute both Pasch cuts and a globally feasible dyadic-component ceiling witness."""
import itertools
import json
import sys
import numpy as np
from collections import defaultdict
from pathlib import Path

def main(file):
    n=137
    data=np.load(file)
    q=np.vstack([data['res'],data['charges']]);best=q.max(axis=0)
    regret=best-q
    g=q[0]-q[1:].max(axis=0)
    offsets=[0]+[sum((n-j)**2 for j in range(1,d)) for d in range(1,n)]
    def idx(x,y,d):return offsets[d]+(n-d)*x+y
    triples=((0,1,2),(1,3,4),(2,4,5),(0,3,5))
    patterns=set()
    for colors in itertools.product(range(3),repeat=6):
        channels=[]
        for t in triples:
            a,b,c=(colors[i] for i in t)
            if a==b==c:break
            channels.append(1 if a==b else 2 if b==c else 3 if a==c else 0)
        if len(channels)==4:patterns.add(tuple(channels))
    stars=[];cut=[];count=0
    for d in range(1,(n+1)//2):
        x,y=np.indices((n-2*d,n-2*d)).reshape(2,-1)
        a,b,c,e=idx(x,y,d),idx(x+d,y,d),idx(x+d,y+d,d),idx(x,y,2*d)
        low=np.full(len(a),2**60,dtype=np.int64)
        for v,w,s,t in patterns:
            low=np.minimum(low,regret[v,a]+regret[w,b]+regret[s,c]+regret[t,e])
        h=np.flatnonzero(low)
        stars.extend(zip(low[h],a[h],b[h],c[h],e[h]))
        ids=np.array([a,b,c,e]).T
        prices=g[ids]
        for vs in ids[((prices>0).sum(axis=1)==3)&((prices<0).sum(axis=1)==1)]:
            cut.append(tuple([e for e in vs if g[e]>0]+[e for e in vs if g[e]<0]))
        count+=len(a)
    oldg=g.copy();coupons=0;gain1=0
    for a,b,c,e in sorted(cut,key=lambda t:min(abs(int(oldg[q])) for q in t),reverse=True):
        s=min(g[a],g[b],g[c],-g[e])
        if s<=0:continue
        g[a]-=s;g[b]-=s;g[c]-=s;g[e]+=s
        coupons+=1;gain1+=int(s)
    assert int(oldg.clip(min=0).sum()-g.clip(min=0).sum())==3*gain1
    used=set();gain2=0;pairs=0
    for v,*edges in sorted(stars,reverse=True):
        if used.isdisjoint(edges):
            used.update(edges);gain2+=int(v);pairs+=1
    comp=defaultdict(lambda:np.zeros(4,np.int64))
    for d in range(1,n):
        m=d
        while m%2==0:m//=2
        x,y=np.indices((n-d,n-d)).reshape(2,-1);E=idx(x,y,d)
        classes=(x%m)*m+y%m
        for k in range(4):
            sums=np.zeros(m*m,np.int64); np.add.at(sums,classes,regret[k,E])
            for h,s in enumerate(sums):comp[m,h][k]+=s
    loss=sum(int(min(v)) for v in comp.values())
    gap=2128663830693
    result=dict(side=n,denominator=16,patterns=len(patterns),geometric_stars=count,
                signed_frustrated_stars=len(cut),signed_coupons=coupons,signed_gain=gain1,
                signed_gain_ceiling_times_three=int(oldg.clip(min=0).sum()),
                channel_frustrated_stars=len(stars),disjoint_channel_stars=pairs,
                channel_gain=gain2,margin_after_disjoint_channel_stars=gain2-gap,
                maximum_possible_channel_gain_at_fixed_prices=loss,
                remaining_deficit_at_least=gap-loss)
    print(json.dumps(result,indent=2))
if __name__=='__main__': main(Path(sys.argv[1]))
