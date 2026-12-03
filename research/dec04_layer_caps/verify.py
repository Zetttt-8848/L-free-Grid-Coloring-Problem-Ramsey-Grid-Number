"""Exact two-lag certificate using interval caps at both endpoints."""
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
from math import isqrt
from pathlib import Path
import json
import sys

RESEARCH = Path(__file__).resolve().parents[1]
DUAL = RESEARCH / "dec04_coverage_dual"
DEEP = RESEARCH / "dec04_two_lags"
sys.path[:0] = [str(RESEARCH / "dec04_joint"), str(DUAL), str(RESEARCH / "dec04_rectangles")]
import golomb
from boundary import certify
from boundary_credit import charged_blocks, overlap
from outer_window import correlations

T, B, BG, BLOCK = 44000, 2152, 16380, 5000
WIDTHS = (2,3,4,6,8,10,12,16,20,25,32,40,50,64,80,100,128,160,200,250,320,400,500,640,800,1000,1280,1600,2000,2500)


def refine(previous, colors):
    """Apply the nonuniform rectangular-window inequality of PR #31."""
    limit = len(previous) - 1
    starts = [sum(previous[p-j] for j in range(min(colors,p))) for p in range(limit+1)]
    count = [0, *accumulate(starts)]
    moment = [0, *accumulate(p*v for p,v in enumerate(starts))]
    result = [0]
    for p in range(1, limit+1):
        bound = min(p, result[-1]+1)
        for width in WIDTHS:
            left = max(0,p-width+1)
            pairs = (width-p)*(count[p]-count[left]) + moment[p]-moment[left]
            linear = (p+width-1)*width
            disc = linear**2 + 8*width**2*(p+width-1)*pairs
            bound = min(bound,(linear+isqrt(disc))//(2*width**2))
        result.append(bound)
    for p in range(limit-1,0,-1):
        result[p] = min(result[p],result[p+1])
    return result


def layer_cap(weights, caps):
    """Integrate occupied superlevel sets, storing each run length at its ends."""
    last = len(weights)-1
    lengths = [0]*(last+2)
    area = component_sum = 0
    previous = max(weights)
    left, right = last, 0
    for i in sorted(range(1,last+1),key=weights.__getitem__,reverse=True):
        height = weights[i]
        hull = max(0,right-left+1)
        area += (previous-height)*min(component_sum,caps[hull])
        a, b = lengths[i-1], lengths[i+1]
        merged = a+b+1
        component_sum += caps[merged]-caps[a]-caps[b]
        lengths[i-a] = lengths[i+b] = merged
        left, right = min(left,i), max(right,i)
        previous = height
    return Fraction(area+previous*min(component_sum,caps[last]),sum(weights[1:]))


def run():
    d = golomb.read_inputs()
    golomb.verify_inputs(d)
    den = int(d["window_denominator"])
    r = list(map(int,d["window_correlations"]))+[0]
    A = [(B-i)*r[j]+i*r[j+1] for j in range(200) for i in range(B)]
    m2 = sum(A[1:])
    assert min(A)>=0 and 2*m2+A[0]==B**2*den
    spans = golomb.audit_golomb_spans(golomb.verify_small_golomb_seeds(d["gol_seeds"]),
                                      d["gol_wit_c"],d["gol_limit"])
    assert spans[-1]>len(A)
    ordinary = [0]+[min(golomb.old_cap(p,False),bisect_right(spans,p-1)-1) for p in range(1,len(A))]
    binary = refine(ordinary,2)
    ternary = refine(binary[:T+1],3)
    C = correlations(T)
    mass = sum(C[1:])
    theta = Fraction(sum((v-w)*ternary[i] for i,(v,w) in enumerate(zip(C[1:],C[2:]+[0]),1)),mass)
    eta = layer_cap(A,binary)
    assert 0<theta<1 and 0<eta<1
    db = Fraction(sum(i*v for i,v in enumerate(C)),mass)
    hb = Fraction(sum(i*v for i,v in enumerate(A)),m2)
    saving = overlap(C,ternary,BLOCK)
    assert 0<saving<BLOCK*theta
    comparisons = [(DUAL/"pooled_filters.json",B),(DEEP/"deep_filters.json",BG)]
    def comparison(path,width):
        norm,loss,_ = certify(d,path,width,Fraction(1))
        return norm,theta*loss-saving*charged_blocks(d,path,width,BLOCK)
    (n1,c1),(n2,c2) = [comparison(*entry) for entry in comparisons]
    u,v = c1/12,eta*c2/24
    a0,b0 = Fraction(r[0],B*den),Fraction(r[0],BG*den)
    for n,sign in [(21927256,1),(21927255,-1)]:
        for path,width in comparisons:
            band = max(map(len,json.loads(path.read_bytes())))*(width//4)
            assert n-T-len(A)>2*band+200*width+T
        p = n-db
        k = (p-Fraction(3*n*C[0],2*mass))/48
        assert k>u>=0 and 2*(k-u)>(p+n1)*a0>0
        g = ((k-u)**2/(p+n1)-k*a0)/(2*(1-a0))
        q = p-hb+n2
        assert g>v>=0 and 2*(g-v)>q*b0>0
        margin = (g-v)**2-q*(1+(g-1)*b0)
        assert margin*sign>0
        print(n,margin)


if __name__ == "__main__":
    run()
