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
    B=2080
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
    lo=21933545-T+1
    hi=21933546-1
    def q(p):return 4599+bisect_right(lengths,p)
    v=2*sum((q(lo-t)+q(lo-t-1))*weights[t] for t in range(1,200*B))
    allv=[v]
    for p in range(lo,hi):
        for l in lengths[bisect_right(lengths,p-len(weights)):bisect_right(lengths,p)]:
            for t in (p-l,p+1-l):
                if 0<t<200*B:v+=2*weights[t]
        allv.append(v)
    import importlib.util
    dual=Path(__file__).resolve().parent.parent/"dec04_coverage_dual"
    spec=importlib.util.spec_from_file_location("table_check",dual/"independent.py")
    gate=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    gd=4*20*1048576
    hd=2000000*gd
    norm=F(200*B-1)
    loss=F(0)
    for side,filter_ in zip((1,-1),json.loads((dual/"pooled_filters.json").read_bytes())):
        L=len(filter_)
        check_area=[F(0)]*L
        for prob,row in zip(pi,g):
            kernel=[int(x*1048576) for x in row[::side] for _ in range(4)]
            test=gate.convolve(filter_,kernel)[:L]
            norm+=prob*(B//4)*F(sum(v*v-hd*hd for v in test),hd*hd)
            adj=gate.convolve(test+[hd]*(len(kernel)-1),kernel[::-1])
            for j in range(L):
                check_area[j]+=prob*F(adj[len(kernel)-1+j],gd*hd)
        deficits=[max(0,1-a) for a in check_area]+[0]
        b=B//4
        loss+=F(sum((b+1)*left+(b-1)*right for left,right in zip(deficits,deficits[1:])))/2
    for n,want_floor in ((21933546,4383),(21933545,-381)):
        P=n-dbar+norm
        k=(2*mass*(n-dbar)-3*n*corr[0])/(96*mass)
        cost=theta*loss/12
        total_energy=sum(corr[t]*allv[n-t-lo] for t in range(1,T))
        E=F(total_energy,mass*B*B*den)+k*F(rs[0],B*den)
        need(k>cost and 2*(k-cost)>P*F(rs[0],B*den))
        score=(k-cost)**2-P*E
        print(n,score)
        need(score//1==want_floor)
if __name__=="__main__":run()
