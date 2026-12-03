"""Certify the whole-square outer inequality with a common coverage price."""
from bisect import bisect_right
from fractions import Fraction as F
from itertools import accumulate
from math import isqrt
from pathlib import Path
import argparse
import sys
from boundary import certify, INVERSE_BOUND

HERE = Path(__file__).resolve().parent
N = 21_939_448
B = 1952
J = 12
T = 35990
BETA = F(1649166, 100000)
K_MIN = 456000


def cap_profile(data, lo, hi):
    thresholds = data["inner_thresholds"]
    r = list(map(int, data["window_correlations"])) + [0]
    den = int(data["window_denominator"])
    weight = [(B-u)*r[j]+u*r[j+1] for j in range(200) for u in range(B)]
    end = len(weight)-1
    if thresholds[0] > lo-end-23 or hi >= thresholds[-1]:
        raise ValueError("Golomb threshold range")
    prefix = list(accumulate(weight))
    def sum_lags(h):
        return prefix[min(h,end)]-weight[0] if h>0 else 0
    # profiled[h] = total of up to 24 staggered Golomb capacities.
    energy = 2*24*4599*sum_lags(end)
    for length in thresholds:
        energy += 2*sum(sum_lags(lo-length-j) for j in range(24))
    a = B*B*den*BETA.denominator
    caps = []
    for p in range(lo, hi+1):
        mult = p*BETA.denominator+B*BETA.numerator
        b = mult * J * weight[0]
        c = mult * J * energy
        m = (b + isqrt(b*b+4*a*c))//(2*a)
        # If M exceeds m, density and lambda permit the certified beta.
        if m+1 < J*K_MIN or a*(m+1)**2 <= b*(m+1)+c:
            raise ValueError("root isolation or density assumption")
        caps.append(m)
        # At p+1 an indicator threshold changes at t=p+1-length-j.
        start = bisect_right(thresholds,p-end-23)
        stop = bisect_right(thresholds,p)
        for length in thresholds[start:stop]:
            upper = min(end,p+1-length)
            lower = max(1,p+1-length-23)
            if lower <= upper:
                energy += 2*(sum_lags(upper)-sum_lags(lower-1))
    return caps


def main(upstream):
    sys.path.insert(0,str(upstream))
    from golomb import read_inputs, verify_inputs
    d = read_inputs()
    verify_inputs(d)
    _, _, beta = certify(d,HERE/"filters.json",B,INVERSE_BOUND)
    if beta>BETA or (N+B*BETA)/(J*K_MIN)>INVERSE_BOUND:
        raise ValueError("coverage bound")
    # Literal positive window has autocorrelations as base-2^160 digits.
    w = [i*(T+1-i)*(5*(T+1)**2+6*i*(T+1-i)) for i in range(1,T+1)]
    unit = 20
    if T*max(w)**2 >= 256**unit:
        raise ValueError("carry")
    def pack(items):
        return int.from_bytes(b"".join(v.to_bytes(unit,"little") for v in items),"little")
    raw = (pack(w)*pack(reversed(w))).to_bytes(unit*(2*T-1),"little")
    corr = [int.from_bytes(raw[unit*(T-1+i):unit*(T+i)],"little") for i in range(T)]
    lo = N-T
    hi = N-1
    if lo <= 2*1040*(B//4):
        raise ValueError("overlap between end zones")
    caps = cap_profile(d,lo,hi)
    for n in (N,N-1):
        score = -3*n*corr[0] + 2*sum((n-i-4*caps[n-i-lo])*corr[i] for i in range(1,T))
        print(n,score)
        if (score>0)!=(n==N):
            raise ValueError("unexpected sign")


if __name__=="__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--upstream",type=Path,default=HERE.parent/"dec04_joint")
    main(cmd.parse_args().upstream)
