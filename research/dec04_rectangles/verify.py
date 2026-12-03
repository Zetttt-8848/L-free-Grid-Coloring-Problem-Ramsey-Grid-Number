"""Exact secondary-lag capacity from all 24 distinct starting positions."""
from bisect import bisect_right
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dec04_joint"))
import golomb

old = golomb.read_inputs()
golomb.verify_inputs(old)
alpha = Fraction(old["window_table_excess"])
B,j = 2080,12


r=list(map(int,old["window_correlations"]))+[0]
den=old["window_denominator"]
lengths=old["inner_thresholds"]

ends=[0]
for a,b in zip(r,r[1:]):
    ends.append(ends[-1]+B*B*a+B*(B-1)//2*(b-a))
def mass(h):
    if h<=0:return 0
    q,t=divmod(min(200*B,h+1),B)
    partial=t*B*r[q]+t*(t-1)//2*(r[q+1]-r[q]) if t else 0
    return ends[q]+partial-B*r[0]
full=mass(200*B-1)
@cache
def component(p):
    assert lengths[0]<=p-200*B and p<lengths[-1]
    lo=bisect_right(lengths,p-200*B+1)
    hi=bisect_right(lengths,p-1)
    return (4599+lo)*full+sum(mass(p-L) for L in lengths[lo:hi])
S=81
unpriced=sum(min(24,t) for t in range(1,S+1))
loss=unpriced-sum(min(8,t)+min(24,2*(t//10)+max(0,t%10-8)) for t in range(1,S+1))
def lag_price(h):
    q,t=divmod(h,B)
    return (B-t)*r[q]+t*r[q+1]
from collections import deque
mins=[0]*(200*B)
buf=deque()
for h in range(1,200*B):
    price=lag_price(h)
    while buf and buf[-1][1]>=price:buf.pop()
    buf.append((h,price))
    while buf[0][0]<=h-S:buf.popleft()
    mins[h]=buf[0][1]
def bonus(p):
    first=bisect_right(lengths,p-(200*B-1)-1)
    last=bisect_right(lengths,p-S)
    return loss*sum(mins[p-L] for L in lengths[first:last])
print("shift losses",S,loss)
assert all(b-a>2*S for a,b in zip(lengths,lengths[1:]))

from local_caps import theta,ans,C
corr=C
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "dec04_coverage_dual"))
from boundary import certify
norm,L,_=certify(old,Path(__file__).resolve().parents[1] / "dec04_coverage_dual" / "pooled_filters.json",B,Fraction(1))
from boundary_credit import charged_blocks,overlap
gblock=5000
credit=charged_blocks(old,Path(__file__).resolve().parents[1] / "dec04_coverage_dual" / "pooled_filters.json",B,gblock)*overlap(corr,ans,gblock)
print("credit",float(credit))
W=sum(corr[1:])
mean=Fraction(sum(i*v for i,v in enumerate(corr)),W)
@cache
def full_energy(p):
    return sum(component(p-i) for i in range(24))-bonus(p)
def test(n):
    # Both signed boundary rows and the entire target range of each anchor fit.
    assert n-len(corr) > 2*(1040*(B//4)+200*B+len(corr))
    k=(n-mean-Fraction(3*n*corr[0],2*W))/48
    P=n-mean+norm
    cost=(theta*L-credit)/12
    v=Fraction(sum(w*full_energy(n-i) for i,w in enumerate(corr[1:],1)),6*W*den*B**2)
    a0=Fraction(r[0],B*den)
    assert k>cost and 2*(k-cost)>P*a0
    return (k-cost)**2-P*(k*a0+v)
for side, floor in [(21933195,2705),(21933194,-2073)]:
    score=test(side)
    if score//1!=floor: raise ValueError("margin mismatch")
    print(side,score)
