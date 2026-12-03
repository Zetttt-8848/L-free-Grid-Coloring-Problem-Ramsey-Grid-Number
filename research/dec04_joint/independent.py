"""Direct-position proof check for independent disjoint-class occupancy."""
from argparse import ArgumentParser
from bisect import bisect_right
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import hashlib,json,lzma

HERE=Path(__file__).resolve().parent

def need(ok):
    if not ok: raise ValueError("certificate mismatch")

def check():
    blob=(HERE/"inputs.json.xz").read_bytes()
    need(hashlib.sha256(blob).hexdigest()=="bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb")
    d=json.loads(lzma.decompress(blob))
    B=1850
    alpha=F(d["window_table_excess"])
    def read(name):
        return [[F(v) for v in s.split(",")] for s in d["table_ascii"][name].splitlines()]
    g,h,pi=read("G"),read("H"),read("p")[0]
    D=1811
    inv=(21945000+B*alpha-D)/(12*456500)
    total=F(0)
    for i in range(6):
        for side in (1,-1):
            used=F(0)
            for j in range(200):
                t=j if side==1 else -1-j
                step=inv*g[i][t]/(20*B)
                first=h[i][t]-inv*used/20-step*(side==1)
                u=lcm(step.denominator,first.denominator)
                v=int(u*first);inc=int(u*step)
                total+=pi[i]*F(sum(max(0,v-s*inc)**2 for s in range(B)),u*u)
                used+=g[i][t]
    need(total>=D)
    print("Literal position sum proves D >= 1811 at its actual test scalar.")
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
    low=21944827-T+1
    high=21944828-1
    need(lengths[0]<=low-200*B and high<lengths[-1] and high<=21945000)
    def q(p):return 4599+bisect_right(lengths,p)
    energy=2*sum(weights[t]*(q(low-t)+q(low-t-1)) for t in range(1,len(weights)))
    m=12*456500-1
    a=B**2*den*alpha.denominator
    profile=[]
    for p in range(low,high+1):
        mult=(p-D)*alpha.denominator+B*alpha.numerator
        def excluded(v):
            return a*v*v>mult*(12*v*weights[0]+144*energy)
        while not excluded(m+1):
            m+=1
        need(m+1>=12*456500 and excluded(m+1))
        profile.append(m)
        # Advance p by one. Each Golomb threshold changes at two adjacent lags.
        begin=bisect_right(lengths,p-len(weights))
        end=bisect_right(lengths,p)
        for threshold in lengths[begin:end]:
            for t in (p-threshold,p+1-threshold):
                if 1<=t<len(weights):
                    energy+=2*weights[t]
    for n,want in ((21944828,413277637114925567235284066336008394141581584),
                   (21944827,-556579199210066282781417788010459649190081232)):
        val=-3*n*corr[0]
        for shift in range(1,T):
            p=n-shift
            val+=2*(p-4*profile[p-low])*corr[shift]
        need(val==want)
        print(n,val)

if __name__=="__main__":
    check()
