"""Direct cross-check of cross-lag density, variance, convolution and energies."""
from bisect import bisect_right
from fractions import Fraction as F
from math import isqrt,lcm
from pathlib import Path
import hashlib,json,lzma

def run():
    path=Path(__file__).resolve().parent.parent/"dec04_joint"/"inputs.json.xz"
    check=path.read_bytes()
    assert hashlib.sha256(check).hexdigest()=="bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb"
    d=json.loads(lzma.decompress(check))
    B=1930
    alpha=F(d["window_table_excess"])
    def matrix(n):
        return [[F(v) for v in s.split(",")] for s in d["table_ascii"][n].splitlines()]
    g,h,pi=matrix("G"),matrix("H"),matrix("p")[0]
    def need(ok):
        if not ok:raise ValueError("independent audit mismatch")
    T=35990
    w=[j*(T+1-j)*(5*(T+1)**2+6*j*(T+1-j)) for j in range(1,T+1)]
    size=20
    need(T*max(w)**2<256**size)
    def packed(a):return int.from_bytes(b"".join(v.to_bytes(size,"little") for v in a),"little")
    coeff=(packed(w)*packed(w[::-1])).to_bytes(size*(2*T-1),"little")
    corr=[int.from_bytes(coeff[size*(T-1+d):size*(T+d)],"little") for d in range(T)]
    lengths=d["inner_thresholds"]
    rs=list(map(int,d["window_correlations"]))+[0]
    den=int(d["window_denominator"])
    # Form the entire length-200B discrete correlation array.
    weights=[(B-t)*rs[b]+t*rs[b+1] for b in range(200) for t in range(B)]

    # Dynamic table of integer local occupancy caps for all lengths and levels.
    cap=[0]*T
    for r in (1,2,3):
        nxt=[0]*T
        for s in range(1,T):
            gamma=1 if r==1 else r*cap[s]
            lim=min(s,(1+isqrt(8*s-7))//2) if r==1 else s
            for w in (4,8,12,18,24,35,50,70,100,140,200,280,400,600,850,1200,1800):
                l=s+w-1
                u=(l+isqrt(l*l+4*l*w*gamma*(w-1)))//(2*w)
                need(w*(u+1)**2>l*(u+1+(w-1)*gamma))
                lim=min(lim,u)
            nxt[s]=lim
        cap=nxt
    mass=sum(corr[1:])
    theta=F(sum(corr[t]*(cap[t]-cap[t-1]) for t in range(1,T)),mass)
    dbar=F(sum(t*corr[t] for t in range(1,T)),mass)
    lo=21940915-T+1
    hi=21940916-1
    def q(p):return 4599+bisect_right(lengths,p)
    v=2*sum((q(lo-t)+q(lo-t-1))*weights[t] for t in range(1,200*B))
    allv=[v]
    for p in range(lo,hi):
        for l in lengths[bisect_right(lengths,p-len(weights)):bisect_right(lengths,p)]:
            for t in (p-l,p+1-l):
                if 0<t<200*B:v+=2*weights[t]
        allv.append(v)
    for n,want_floor in ((21940916,780),(21940915,-4076)):
        P=n-dbar+B*alpha
        k=(2*mass*(n-dbar)-3*n*corr[0])/(96*mass)
        inv=theta*(P-3900)/(12*k)
        total=F(0)
        for i in range(6):
            for rev in (False,True):
                used=F(0)
                for j in range(200):
                    t=~j if rev else j
                    slope=g[i][t]*inv/(20*B)
                    first=h[i][t]-used*inv/20-(0 if rev else slope)
                    a=lcm(first.denominator,slope.denominator)
                    x=int(first*a); b=int(slope*a)
                    total+=pi[i]*F(sum(max(0,x-z*b)**2 for z in range(B)),a*a)
                    used+=g[i][t]
        need(total>=3900)
        total_energy=sum(corr[t]*allv[n-t-lo] for t in range(1,T))
        E=F(total_energy,mass*B*B*den)+k*F(rs[0],B*den)
        score=k*k-(P-3900)*E
        print(n,score)
        need(score//1==want_floor)
if __name__=="__main__":run()
