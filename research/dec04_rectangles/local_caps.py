from bisect import bisect_right
from itertools import accumulate
from math import isqrt
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'dec04_joint'))
import golomb

N=40500
d=golomb.read_inputs()
spans=golomb.audit_golomb_spans(golomb.verify_small_golomb_seeds(d['gol_seeds']),d['gol_wit_c'],d['gol_limit'])
prev=[0]+[min(golomb.old_cap(p,False),bisect_right(spans,p-1)-1) for p in range(1,N+1)]
def refine(prev,s):
    # The window only needs to be a valid one, not globally optimal.
    widths=(2,3,4,6,8,10,12,16,20,25,32,40,50,64,80,100,128,160,200,250,320,400,500,640,800,1000,1280,1600,2000,2500)
    V=[sum(prev[p-i] for i in range(min(s,p))) for p in range(N+1)]
    I=[0,*accumulate(V)]
    J=[0,*accumulate(t*v for t,v in enumerate(V))]
    ans=[0]
    for p in range(1,N+1):
        best=min(p,ans[-1]+1)
        for w in widths:
            a=max(0,p-w+1)
            v=(w-p)*(I[p]-I[a])+J[p]-J[a]
            b=(p+w-1)*w
            disc=b*b+8*w*w*(p+w-1)*v
            best=min(best,(b+isqrt(disc))//(2*w*w))
        ans.append(best)
    # Monotonicity by embedding, if any bound at a longer span is tighter.
    for p in range(N-1,0,-1):ans[p]=min(ans[p],ans[p+1])
    return ans
ans=refine(refine(prev,2),3)
from outer_window import correlations
C=correlations(N)
theta=Fraction(sum((x-y)*e for x,y,e in zip(C[1:],C[2:]+[0],ans[1:])),sum(C[1:]))
print('theta',float(theta),theta)
print('sample caps',[(t,ans[t]) for t in (5,50,500,5000,35000)])
