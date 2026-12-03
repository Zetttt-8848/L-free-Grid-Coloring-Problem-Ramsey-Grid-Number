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

T=35990
B=2080

def run():
    d=golomb.read_inputs()
    golomb.verify_inputs(d)
    cross=Path(__file__).resolve().parent.parent/"dec04_cross_lag"
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location("cross",cross/"verify.py")
    cross_lag=module_from_spec(spec)
    spec.loader.exec_module(cross_lag)
    C=physical_correlations()
    mass=sum(C[1:]); d_mean=F(sum(i*w for i,w in enumerate(C)),mass)
    theta=F(sum((a-b)*cross_lag.cap(s,3) for s,(a,b) in enumerate(zip(C[1:],C[2:]+[0]),1)),mass)
    den=int(d["window_denominator"]);r=list(map(int,d["window_correlations"]))+[0]
    dual=Path(__file__).resolve().parent.parent/"dec04_coverage_dual"
    sys.path.insert(0,str(dual))
    from boundary import certify
    norm,loss,_=certify(d,dual/"pooled_filters.json",B,F(1))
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
        k=(n-d_mean-F(3*n*C[0],2*mass))/48
        P=n-d_mean+norm
        cost=theta*loss/12
        V=F(sum(c*energy(n-i) for i,c in enumerate(C[1:],1)),mass*B**2*den)
        a0=F(r[0],B*den)
        if not (k>cost and 2*(k-cost)>P*a0):
            raise ValueError('positive increasing part of quadratic')
        z=(k-cost)**2-P*(k*a0+V)
        return z
    for n,target in ((21933546,4383),(21933545,-381)):
        z=margin(n)
        if z//1!=target:raise ValueError("certificate margin")
        print(n,z)
if __name__=="__main__":run()
