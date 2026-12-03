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
B, T, S, J = 1850, 35990, 81, 12
floor_D = 1811
# Recompute the credited boundary intervals with a common integer denominator per bin.
inv = (21945000+B*alpha)/(12*456500)
dvalue = Fraction(0)
for weights, targets, probability in zip(G, H, probabilities):
    for sign in (1,-1):
        previous = Fraction(0)
        for weight,target in zip(weights[::sign],targets[::sign]):
            start = target-inv*previous/20
            step = inv*weight/(20*B)
            denominator = start.denominator*step.denominator
            origin, slope = int(start*denominator), int(step*denominator)
            first = int(sign == 1)
            squares = sum(max(0,origin-slope*u)**2 for u in range(first,first+B))
            dvalue += probability*Fraction(squares,denominator**2)
            previous += weight
assert dvalue >= floor_D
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
small,large = 21944797,21944798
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
    factor = (p-floor_D)*alpha.denominator+B*alpha.numerator
    a = den*B**2*alpha.denominator
    b = factor*J*prices[0]
    c = 2*factor*J*(total-saving)
    m = (b+isqrt(b*b+4*a*c))//(2*a)
    assert 400*B<p<=21945000 and m+1>=12*456500
    assert a*m*m <= b*m+c and a*(m+1)**2>b*(m+1)+c
    caps.append(m)
# Pack the quartic weight vector as integer digits large enough for carry-free multiplication.
w = [i*(T+1-i)*(5*(T+1)**2+6*i*(T+1-i)) for i in range(1,T+1)]
size = ((T*max(w)**2).bit_length()+7)//8
def pack(vector):
    return int.from_bytes(b"".join(x.to_bytes(size,"little") for x in vector),"little")
product = (pack(w)*pack(reversed(w))).to_bytes((2*T-1)*size,"little")
def correlation(d):
    pos = (T-1+d)*size
    return int.from_bytes(product[pos:pos+size],"little")
for n,want in ((large,310367739725188808737774990753332892598590224),
               (small,-659011513335518523414109516987925854388962800)):
    result = -3*n*correlation(0)
    for d in range(1,T):
        result += 2*(n-d-4*caps[n-d-low])*correlation(d)
    assert result == want
    print(n,result)
