"""Generate rational weak-duality certificates across T14 rainbow-count cases."""
import json,gzip,sys,importlib.util, time
from pathlib import Path
from fractions import Fraction
from math import ceil
from itertools import accumulate
import numpy as np
from scipy.optimize import linprog
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'consumer'))
from transfer import UP,square_transfer
from integer_lift import TABLE

DEN=1000
def layout():
    vpath=UP/'verify.py';sp=importlib.util.spec_from_file_location('pinned',vpath)
    v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
    cert=square_transfer(v.read_json(UP/'certificate.json.xz'),137)
    cs,_,kis,*_=v.build_phys_geom(14)
    rays=v.directional_rays(14,cs)
    B=[p for p,k in rays]; rhs=[k for p,k in rays]
    typ=[]
    for n,table in TABLE.items():
        for dx in range(15-n):
            for dy in range(dx+1):
                B.append([int(dx<=x and dy<=y and y-dy<=x-dx and x+d-dx<=n-2) for d,x,y,*_ in cs]);typ.append(n)
    rules=[]
    for idx,r in enumerate(cert['rules']):
        if r['order']!=14:continue
        w=np.asarray(r['weights'],dtype='int64')
        if r['sym']:w=w[kis]
        rules.append((idx,2*len(r['translations_xy']),w))
    return rules,np.array(B),rhs,typ
def thresholds(t,rhs,typ):
    cut=[]
    for n in typ:
        table=TABLE[n]
        cut.append(min(k for k in range(min(table),max(table)+2) if table.get(k,15)<=t))
    return np.asarray(rhs+cut,dtype='int64')
def exact(w,B,b,t,y):
    # t=20 abbreviates >=20, so buy all further negative remainders.
    res=np.sort(w*DEN-y@B)
    total=int(y@b+res[:t].sum()+(np.minimum(res[t:],0).sum() if t==20 else 0))
    return -(-total//DEN)
def main():
    rules,B,rhs,typ=layout()
    # All cells with identical coefficients in every cut are interchangeable
    # in the LP only when they also have equal objective values.
    records=[];gain=0;oldsum=0
    for idx,m,w in rules:
        base=max(int(np.sort(w)[:15].sum()),max(ceil(k*min(Fraction(int(a),int(j)) for a,j in zip(w,p))) for k,p in zip(rhs,B)))
        A,inv,ct=np.unique(np.column_stack((B.T,w)),axis=0,return_inverse=True,return_counts=True)
        G=A[:,:-1].T;o=A[:,-1]
        bounds=list(zip([0]*len(ct),ct))
        modes=[];lbs=[]
        for t in range(15,21):
            b=thresholds(t,rhs,typ)
            if t==20:
                ans=linprog(o,A_ub=-np.vstack([G,np.ones(len(ct))]),b_ub=-np.append(b,t),bounds=bounds,method='highs')
            else:
                ans=linprog(o,A_ub=-G,b_ub=-b,A_eq=np.ones((1,len(ct))),b_eq=[t],bounds=bounds,method='highs')
            if ans.success:
                y=np.maximum(0,np.rint(-DEN*ans.ineqlin.marginals[:len(b)])).astype('int64')
            else:y=np.zeros(len(b),dtype='int64')
            lb=exact(w,B,b,t,y)
            modes.append([[int(i),int(y[i])] for i in np.flatnonzero(y)])
            lbs.append(lb)
        new=max(min(lbs),base)
        records.append([idx,m,base,new,modes,lbs])
        gain+=m*(new-base);oldsum+=m*base
    data={'denominator':DEN,'old':oldsum,'gain':gain,'improved':sum(r[3]>r[2] for r in records),'records':records}
    (HERE/'simultaneous.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    print({k:v for k,v in data.items() if k!='records'})
if __name__=='__main__':main()
