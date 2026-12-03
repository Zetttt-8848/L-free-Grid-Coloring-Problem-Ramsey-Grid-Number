"""Independent audit by sweeping physical interval lengths and direct integer convolution."""
from bisect import bisect_right
from fractions import Fraction
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dec04_joint"))
from golomb import read_inputs, verify_inputs

data = read_inputs()
G, H, probabilities = verify_inputs(data)
alpha = Fraction(data["window_table_excess"])
B, T, S, J = 2080, 40500, 81, 12

# Max late charges from 12 colored bins, exhaustively optimizing each integer histogram sum.
dp = [0] + [-10**5]*S
for _ in range(12):
    dp = [max(dp[t-v]+min(2,max(0,v-8)) for v in range(t+1)) for t in range(S+1)]
loss = sum(min(24,t)-dp[t]-min(t,8) for t in range(1,S+1))
assert loss == 448

thresholds = data["inner_thresholds"]
r = list(map(int,data["window_correlations"]))+[0]
den = int(data["window_denominator"])
hmax = 200*B-1
def coef(h):
    b,t = divmod(h,B)
    return (B-t)*r[b]+t*r[b+1]
prices = [coef(h) for h in range(hmax+1)]
small,large = 21933194,21933195
low,high = small-T+1,large-1
assert thresholds[0]<low-hmax-24 and thresholds[-1]>high
assert all(b-a>2*S for a,b in zip(thresholds,thresholds[1:]))
def cap(v):
    return 4599+bisect_right(thresholds,v)
u = sum(cap(low-hmax-j) for j in range(24))
total = u*prices[hmax]
for h in range(hmax-1,0,-1):
    v = low-h
    u += cap(v)-cap(v-24)
    total += u*prices[h]
# Raising p by one adds coef(p-L-j) for every Golomb threshold and rank j.
length = high-low+1
slope_diff = [0]*(length+1)
intercept_diff = [0]*(length+1)
for L in thresholds:
    for rank in range(24):
        start = L+rank
        if start+1>high or start+hmax<=low: continue
        for b in range(200):
            first = max(low+1,start+max(1,b*B))
            last = min(high,start+(b+1)*B-1)
            if first>last: continue
            slope = r[b+1]-r[b]
            intercept = B*r[b]-slope*(start+b*B-low)
            for index,sign in ((first-low,1),(last+1-low,-1)):
                slope_diff[index]+=sign*slope
                intercept_diff[index]+=sign*intercept
caps = []
slope = intercept = 0
for p in range(low,high+1):
    k = p-low
    slope+=slope_diff[k]
    intercept+=intercept_diff[k]
    total+=k*slope+intercept
    saving = 0
    for L in thresholds[bisect_right(thresholds,p-hmax-1):bisect_right(thresholds,p-S)]:
        hi = p-L
        lo = hi-S+1
        assert 1<=lo<=hi<=hmax
        candidates = [prices[lo],prices[hi]]
        knot = ((lo+B-1)//B)*B
        if knot<=hi: candidates.append(prices[knot])
        saving += loss*min(candidates)
    caps.append(total-saving)
# Pack the quartic weight vector as integer digits large enough for carry-free multiplication.
w = [i*(T+1-i)*((T+1)**2+i*(T+1-i)) for i in range(1,T+1)]
size = ((T*max(w)**2).bit_length()+7)//8
def pack(vector):
    return int.from_bytes(b"".join(x.to_bytes(size,"little") for x in vector),"little")
product = (pack(w)*pack(reversed(w))).to_bytes((2*T-1)*size,"little")
def correlation(d):
    pos = (T-1+d)*size
    return int.from_bytes(product[pos:pos+size],"little")
from itertools import accumulate
from math import lcm
import json
from golomb import old_cap, verify_small_golomb_seeds, audit_golomb_spans
base=audit_golomb_spans(verify_small_golomb_seeds(data["gol_seeds"]),data["gol_wit_c"],data["gol_limit"])
local=[0]+[min(old_cap(p,False),bisect_right(base,p-1)-1) for p in range(1,T+1)]
for num in (2,3):
    v=[sum(local[p-j] for j in range(num) if j<p) for p in range(T+1)]
    prefix=[0,*accumulate(v)]
    result=list(range(T+1))
    for width in (2,3,4,6,8,10,12,16,20,25,32,40,50,64,80,100,128,160,200,250,320,400,500,640,800,1000,1280,1600,2000,2500):
        weighted=0
        for p in range(1,T+1):
            weighted+=(width-1)*v[p-1]-(prefix[p-1]-prefix[max(0,p-width)])
            n=p+width-1
            linear=n*width
            upper=(linear+isqrt(linear**2+8*width**2*n*weighted))//(2*width**2)
            result[p]=min(result[p],upper)
    for i in range(1,T+1): result[i]=min(result[i],result[i-1]+1)
    for i in reversed(range(T)):result[i]=min(result[i],result[i+1])
    local=result
C=[correlation(i) for i in range(T)]
assert all(x>y>0 for x,y in zip(C,C[1:]))
mass=sum(C[1:])
theta=Fraction(sum(C[t]*(local[t]-local[t-1]) for t in range(1,T)),mass)
mean=Fraction(sum(t*x for t,x in enumerate(C)),mass)
# Construct both comparison rows and the full piecewise-linear deficiency envelopes.
import importlib.util
dual=Path(__file__).resolve().parents[1]/"dec04_coverage_dual"
spec=importlib.util.spec_from_file_location("archived_check",dual/"independent.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
filters=json.loads((dual/"pooled_filters.json").read_bytes())
gd=20*2**20*4
hd=2*10**6*gd
width=B//4
chunk=5000
norm=Fraction(200*B-1)
loss=Fraction(0)
block_pay=Fraction(0)
for direction,kernel in zip((1,-1),filters):
    size=len(kernel)
    coverage=[0]*size
    for row,prob in zip(G,probabilities):
        w=[int(x*2**20) for x in row[::direction] for _ in range(4)]
        h=mod.convolve(w,kernel)[:size]
        norm+=prob*width*Fraction(sum(z*z-hd*hd for z in h),hd**2)
        adj=mod.convolve(h+[hd]*(len(w)-1),w[::-1])
        coverage=[x+prob*Fraction(y,hd*gd) for x,y in zip(coverage,adj[len(w)-1:])]
    knot=[max(0,1-z) for z in coverage]+[0]
    loss+=sum((width+1)*x+(width-1)*y for x,y in zip(knot,knot[1:]))/2
    for lo in range(0,size*width-chunk+1,chunk):
        first=lo//width
        last=(lo+chunk-1)//width+1
        block_pay+=Fraction((min(knot[first:last+1])*1000000)//1,1000000)
# Bound agreement via the largest possible shared right block and its two triangular fringes.
def saturated(length):
    cap=local[length]
    values=[]
    for _ in range(4):
        val=min(length,cap)
        values.append(val)
        length-=val
    assert length==0
    return values
anchors=saturated(chunk)
edge=sum(v*(v-1)//2 for v in anchors)+sum(local[:chunk])
upper=[chunk*local[s] for s in range(T)]
for t in range(chunk,T):
    common=sum(a*b for a,b in zip(anchors,saturated(t-chunk+1)))
    upper[t]=min(upper[t],edge+common)
block_bound=Fraction(sum(C[t]*(upper[t]-upper[t-1]) for t in range(1,T)),mass)
paid=(theta*loss-(chunk*theta-block_bound)*block_pay)/12
for n,expected in ((large,2705),(small,-2073)):
    k=(n-mean-Fraction(3*n*C[0],2*mass))/48
    P=n-mean+norm
    energy=k*Fraction(r[0],B*den)+Fraction(sum(C[t]*caps[n-t-low] for t in range(1,T)),6*mass*B**2*den)
    assert k>paid and 2*(k-paid)>P*Fraction(r[0],B*den)
    margin=(k-paid)**2-P*energy
    assert margin//1==expected
    print(n,margin)
