"""Compute a joint capacity profile for twelve disjoint binary-source sets."""
from bisect import bisect_right
from fractions import Fraction as F
from functools import cache
from math import isqrt

J=12
B=1850
P_MAX=21945000
K_MIN=456500
T=35990

def data():
    from golomb import read_inputs,verify_inputs
    d=read_inputs()
    G,H,pi=verify_inputs(d)
    print("Verified all 401 coarse alignments, Golomb span recursion, 18 bands and 201 Golomb thresholds.")
    return d,G,H,pi

def discrepancy(G,H,pi,alpha,lower=0):
    # Evaluate a descending arithmetic progression on each physical bin.
    total=F(0)
    inv=(P_MAX+B*alpha-lower)/(J*K_MIN)
    for i in range(len(pi)):
        for rev in (0,1):
            direction=-1 if rev else 1
            gs=G[i][::direction]
            hs=H[i][::direction]
            prior=F(0)
            for g,h in zip(gs,hs):
                intercept=h-inv*prior/20
                slope=inv*g/(20*B)
                start=intercept-(1-rev)*slope
                if start>0:
                    z=min(B, int(start//slope)+1) if slope else B
                    # z includes a possible terminal zero.
                    squared=z*start**2-z*(z-1)*start*slope+z*(z-1)*(2*z-1)*slope**2/6
                    total+=pi[i]*squared
                prior+=g
    return total

def physical_correlations():
    w=[i*(T+1-i)*(5*(T+1)**2+6*i*(T+1-i)) for i in range(1,T+1)]
    seed=[sum(a*b for a,b in zip(w,w[d:])) for d in range(10)]
    differences=[]
    while seed:
        differences.append(seed[0])
        seed=[b-a for a,b in zip(seed,seed[1:])]
    corr=[]
    for _ in range(T):
        corr.append(differences[0])
        for j in range(9):
            differences[j]+=differences[j+1]
    return corr

def solve():
    old,G,H,pi=data()
    alpha=F(old["window_table_excess"])
    disc=discrepancy(G,H,pi,alpha,int(discrepancy(G,H,pi,alpha)))
    D=disc.numerator//disc.denominator
    print("Joint endpoint discrepancy floor",D,flush=True)
    lengths=old["inner_thresholds"]
    r=list(map(int,old["window_correlations"]))+[0]
    den=int(old["window_denominator"])
    blocks=[0]
    for l,u in zip(r,r[1:]):
        blocks.append(blocks[-1]+B*(B+1)//2*l+B*(B-1)//2*u)
    @cache
    def prefix(h):
        if h<=0:return 0
        j,t=divmod(min(h+1,200*B),B)
        q=blocks[j]
        if t:q+=t*B*r[j]+t*(t-1)//2*(r[j+1]-r[j])
        return q-B*r[0]
    a=den*B**2*alpha.denominator
    @cache
    def cap(p):
        if not (400*B+1<=p<=P_MAX and lengths[0]<=p-200*B and p<lengths[-1]):
            raise ValueError("capacity domain")
        end=200*B-1
        l=bisect_right(lengths,p-end-1)
        u=bisect_right(lengths,p)
        extra=4*(4599+l)*prefix(end)
        for threshold in lengths[l:u]:
            extra+=2*(prefix(p-threshold)+prefix(p-threshold-1))
        q=(p-D)*alpha.denominator+B*alpha.numerator
        b=q*J*B*r[0]
        c=q*J**2*extra
        m=(b+isqrt(b*b+4*a*c))//(2*a)
        if not (m+1>=K_MIN*J and a*(m+1)**2>b*(m+1)+c):
            raise ValueError("joint density or strictness failed")
        return m
    corr=physical_correlations()
    def margin(n):
        return -3*n*corr[0]+2*sum((n-d-4*cap(n-d))*corr[d] for d in range(1,T))
    for n,want in [(21944828,413277637114925567235284066336008394141581584),
                   (21944827,-556579199210066282781417788010459649190081232)]:
        score=margin(n)
        if score!=want:
            raise ValueError("decisive margin mismatch")
        print(n,score)
if __name__=="__main__":
    solve()
