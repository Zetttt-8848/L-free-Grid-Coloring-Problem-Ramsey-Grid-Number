"""Exact secondary-lag capacity from all 24 distinct starting positions."""
from bisect import bisect_right
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dec04_joint"))
import verify as joint

old, g, H, pi = joint.data()
alpha = Fraction(old["window_table_excess"])
B,j = 1850,12
D = 1811
assert joint.discrepancy(g,H,pi,alpha)>=D
r=list(map(int,old["window_correlations"]))+[0]
den=old["window_denominator"]
lengths=old["inner_thresholds"]
corr=joint.physical_correlations()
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
@cache
def lim(p):
    assert 400*B<p<=21945000
    num=(p-D)*alpha.denominator+B*alpha.numerator
    a=den*B**2*alpha.denominator
    b=num*j*B*r[0]
    c=2*num*j*(sum(component(p-i) for i in range(24))-bonus(p))
    k=(b+isqrt(b*b+4*a*c))//(2*a)
    assert k+1>=j*456500 and a*(k+1)**2>b*(k+1)+c
    return k
def margin(n):return -3*n*corr[0]+2*sum((n-h-4*lim(n-h))*corr[h] for h in range(1,len(corr)))
for n, expected in ((21944798,310367739725188808737774990753332892598590224),
                    (21944797,-659011513335518523414109516987925854388962800)):
    result=margin(n)
    if result!=expected: raise ValueError("margin mismatch")
    print(n,result)
