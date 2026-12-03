"""Exact cross-lag average for the four-color square."""
from bisect import bisect_right
from fractions import Fraction as F
from functools import cache
from math import isqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"dec04_joint"))
import golomb
from verify import physical_correlations

WIDTHS=(4,8,12,18,24,35,50,70,100,140,200,280,400,600,850,1200,1800)
B=1930
T=35990

@cache
def cap(n,s):
    if n<=0:return 0
    if s==1:return golomb.old_cap(n,False)
    bound=n
    gamma=s*cap(n,s-1)
    for w in WIDTHS:
        length=n+w-1
        bound=min(bound,(length+isqrt(length**2+4*w*length*gamma*(w-1)))//(2*w))
    return bound

def deficit(G,H,pi,alpha,U):
    total=F(0)
    for i in range(6):
        for rev in (0,1):
            gs=G[i][::-1] if rev else G[i]
            hs=H[i][::-1] if rev else H[i]
            fixed=F(0)
            for w,h in zip(gs,hs):
                step=U*w/(20*B)
                x=h-(U*fixed/20+(1-rev)*step)
                if x>0:
                    t=min(B,1+x//step) if step else B
                    total+=pi[i]*(t*x*x-t*(t-1)*x*step+t*(t-1)*(2*t-1)*step*step/6)
                fixed+=w
    return total

def run():
    d=golomb.read_inputs()
    G,H,pi=golomb.verify_inputs(d)
    alpha=F(d["window_table_excess"])
    C=physical_correlations()
    mass=sum(C[1:]); d_mean=F(sum(i*w for i,w in enumerate(C)),mass)
    theta=F(sum((a-b)*cap(s,3) for s,(a,b) in enumerate(zip(C[1:],C[2:]+[0]),1)),mass)
    den=int(d["window_denominator"]);r=list(map(int,d["window_correlations"]))+[0]
    lengths=d["inner_thresholds"]
    pre=[0]
    for left,right in zip(r,r[1:]):
        pre.append(pre[-1]+B*(B+1)//2*left+B*(B-1)//2*right)
    @cache
    def weight(h):
        if h<=0:return 0
        q,t=divmod(min(h+1,200*B),B)
        z=pre[q]
        if t:z+=t*B*r[q]+t*(t-1)//2*(r[q+1]-r[q])
        return z-B*r[0]
    @cache
    def energy(p):
        if not lengths[0]<=p-200*B<p<lengths[-1]:raise ValueError("Golomb domain")
        s=bisect_right(lengths,p-200*B)
        v=4*(4599+s)*weight(200*B-1)
        for l in lengths[s:bisect_right(lengths,p)]:
            v+=2*(weight(p-l)+weight(p-l-1))
        return v
    def margin(n):
        P=n-d_mean+B*alpha
        k=(n-d_mean-F(3*n*C[0],2*mass))/48
        D=0
        for _ in range(2):D=int(deficit(G,H,pi,alpha,theta*(P-D)/(12*k)))
        V=F(sum(c*energy(n-i) for i,c in enumerate(C[1:],1)),mass*B**2*den)
        a0=F(r[0],B*den)
        z=k*k-(P-D)*(k*a0+V)
        return D,z
    print("Weighted match-density cap",theta)
    for n,sign in ((21940916,1),(21940915,-1)):
        D,z=margin(n)
        if D!=3900 or sign*z<=0:
            raise ValueError("joint sign or discrepancy")
        print(n,D,z)
if __name__=="__main__":run()
