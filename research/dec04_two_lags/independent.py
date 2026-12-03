"""Replay both levels using finite differences of prefix caps and integer convolution."""
from pathlib import Path
from itertools import accumulate
from fractions import Fraction as F
from math import isqrt
from importlib.util import spec_from_file_location,module_from_spec
import json,lzma,hashlib

HERE=Path(__file__).resolve().parent
def need(b,msg):
    if not b:raise ValueError(msg)
def run():
    ROOT=HERE.parent
    raw=(ROOT/"dec04_joint"/"inputs.json.xz").read_bytes()
    need(hashlib.sha256(raw).hexdigest()=="bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb","input")
    d=json.loads(lzma.decompress(raw))
    spec=spec_from_file_location("mult",ROOT/"dec04_coverage_dual"/"independent.py")
    mult=module_from_spec(spec);spec.loader.exec_module(mult)
    def mat(k):
        return [[F(t) for t in line.split(",")] for line in d["table_ascii"][k].splitlines()]
    G=mat("G");pi=mat("p")[0]
    # Independent correlations directly from the original kernel mixture.
    gi=[[int(a*1048576) for a in row] for row in G]
    gd=20*1048576
    r=[sum(p*F(sum(u*v for u,v in zip(row,row[j:])),gd**2) for row,p in zip(gi,pi)) for j in range(200)]+[0]
    den=int(d["window_denominator"])
    need([int(v)*F(1,den) for v in d["window_correlations"]]==r[:-1],"autocorrelations")
    T=44000;B=2152;BG=16380
    w=[i*(T+1-i)*((T+1)**2+i*(T+1-i)) for i in range(1,T+1)]
    C=mult.convolve(w,w[::-1])[T-1:]
    need(all(a>b>0 for a,b in zip(C,C[1:])),"decreasing quartic")
    width=(4,8,12,18,24,35,50,70,100,140,200,280,400,600,850,1200,1800)
    # Local occupancy upper bounds via explicit integer roots, all lengths.
    caps=[0]*(200*B)
    for level in (1,2,3):
        cur=[0]*(T if level==3 else 200*B)
        for s in range(1,len(cur)):
            gam=1 if level==1 else level*caps[s]
            bound=(1+isqrt(8*s-7))//2 if level==1 else s
            for t in width:
                a=s+t-1
                bound=min(bound,(a+isqrt(a*a+4*t*a*gam*(t-1)))//(2*t))
            cur[s]=bound
        if level==2:inner_ps=list(accumulate(cur))
        caps=cur
    mass=sum(C[1:])
    theta=F(sum(v*(caps[i]-caps[i-1]) for i,v in enumerate(C[1:],1)),mass)
    db=F(sum(i*v for i,v in enumerate(C)),mass)
    # Within a coarse bin the drop per step is constant, even at its last index.
    # Discard negative drops and sum the cumulative count caps on each bin.
    an=[int(v*den) for v in r]
    ac=[(B-t)*an[j]+t*an[j+1] for j in range(200) for t in range(B)]
    s0=sum(ac[1:])
    btheta=F(sum(max(0,an[j]-an[j+1])*(inner_ps[(j+1)*B-1]-(inner_ps[j*B-1] if j else 0)) for j in range(200)),s0)
    hb=F(sum(i*v for i,v in enumerate(ac)),s0)
    def table(path,B):
        f=json.loads(path.read_bytes())
        den_g=4*gd;den_h=2000000*den_g
        norm=F(200*B-1);loss=F(0);b=B//4
        for side,co in zip((1,-1),f):
            cov=[F(0)]*len(co)
            for row,prob in zip(gi,pi):
                kern=[x for x in row[::side] for _ in range(4)]
                shape=mult.convolve(kern,co)[:len(co)]
                norm+=prob*b*F(sum(x*x-den_h**2 for x in shape),den_h**2)
                shape.extend([den_h]*(len(kern)-1))
                adj=mult.convolve(shape,kern[::-1])[len(kern)-1:]
                for j in range(len(co)):cov[j]+=prob*F(adj[j],den_g*den_h)
            deficit=[max(0,1-x) for x in cov]+[0]
            loss+=F(sum((b+1)*a+(b-1)*c for a,c in zip(deficit,deficit[1:])))/2
        return norm,loss
    n1,l1=table(ROOT/"dec04_coverage_dual"/"pooled_filters.json",B)
    n2,l2=table(HERE/"deep_filters.json",BG)
    for n,target in ((21927573,776042),(21927572,-252376)):
        p=n-db
        K=(2*mass*p-3*n*C[0])/(96*mass)
        part=K-theta*l1/12
        g=(part*part/(p+n1)-K*r[0]/B)/(2-2*r[0]/B)
        mark=g-theta*btheta*l2/24
        q=p-hb+n2
        need(part>0 and 2*part>(p+n1)*r[0]/B,"first slope")
        need(mark>0 and 2*mark>q*r[0]/BG,"second slope")
        val=mark**2-q*(1+(g-1)*r[0]/BG)
        need(val*10**6//1==target,"double-average margin")
        print(n,val)
if __name__=="__main__":run()
