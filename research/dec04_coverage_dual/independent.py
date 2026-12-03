"""Independent reconstruction with integer convolutions and threshold prefixes."""
from argparse import ArgumentParser
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
from math import lcm
from pathlib import Path
import json
import sys

N, B, T = 21939448, 1952, 35990
BASE = Path(__file__).resolve().parent


def convolve(a,b):
    """Exact nonnegative polynomial multiplication, packed without carries."""
    if min(a)<0 or min(b)<0:
        raise ValueError("negative polynomial coefficient")
    size = (min(len(a),len(b))*max(a)*max(b)).bit_length()//8+1
    def encode(c):
        return int.from_bytes(b"".join(v.to_bytes(size,"little") for v in c),"little")
    output = (encode(a)*encode(b)).to_bytes(size*(len(a)+len(b)-1),"little")
    return [int.from_bytes(output[i:i+size],"little") for i in range(0,len(output),size)]


def table(d):
    raw=d["table_ascii"]
    read=lambda k:[[Fraction(v) for v in row.split(",")] for row in raw[k].splitlines()]
    G, pi=read("G"),read("p")[0]
    prob_den=lcm(*(f.denominator for f in pi))
    probability=[int(f*prob_den) for f in pi]
    gd=4*20*1048576
    hd=2000000*gd
    cd=gd*hd*prob_den
    norm=Fraction(200*B-1)
    loss=Fraction(0)
    b=B//4
    for side,gamma in zip([1,-1], json.loads((BASE/"filters.json").read_bytes())):
        length=len(gamma)
        if length!=1040:raise ValueError("unexpected boundary length")
        values=[0]*length
        for n,row in zip(probability,G):
            kernel=[int(v*1048576) for v in row[::side] for repeat in range(4)]
            h=convolve(gamma,kernel)[:length]
            norm+=Fraction(b*n*(sum(x*x for x in h)-length*hd*hd),prob_den*hd*hd)
            adj=convolve(h+[hd]*(len(kernel)-1),kernel[::-1])
            for i in range(length):
                values[i]+=n*adj[len(kernel)-1+i]
        values.append(cd)
        # Compute every physical positive deficit, including partially filled
        # bins crossing from excess to shortage. This is tighter than a trapezoid.
        short=0
        for a,z in zip(values,values[1:]):
            gap=b*(cd-a)
            slope=a-z
            if min(a,z)>=cd:continue
            short+=sum(max(0,gap+j*slope) for j in range(b))
        loss+=Fraction(short,b*cd)
    if norm+2*Fraction(502,125)*loss>Fraction(1649166,100000)*B:
        raise ValueError("bad coverage coefficient")


def margins(d):
    R=list(map(int,d["window_correlations"]))+[0]
    H=[0]
    for t in range(1,200*B):
        j,i=divmod(t,B)
        H.append(H[-1]+(B-i)*R[j]+i*R[j+1])
    H2=list(accumulate(H))
    def double(t):
        if t<0:return 0
        if t>=len(H):return H2[-1]+(t-len(H)+1)*H[-1]
        return H2[t]
    lengths=d["inner_thresholds"]
    low=N-T
    if not (lengths[0]<=low-len(H)-23 and N-1<lengths[-1]):
        raise ValueError("Golomb capacity range")
    beta=Fraction(1649166,100000)
    if (N+B*beta)/(12*456000)>Fraction(502,125):
        raise ValueError("inverse scalar range")
    hist=[]
    m=12*456000-1
    a=B*B*int(d["window_denominator"])*beta.denominator
    for p in range(low,N):
        last=bisect_right(lengths,p)
        first=bisect_right(lengths,p-(len(H)-1)-23)
        e=24*(4599+first)*H[-1]
        for length in lengths[first:last]:
            e+=double(p-length)-double(p-length-24)
        q=p*beta.denominator+B*beta.numerator
        def fails(k):return a*k*k>q*(12*k*B*R[0]+24*e)
        while not fails(m+1):m+=1
        if m+1<12*456000 or not fails(m+1):
            raise ValueError("invalid capacity")
        hist.append(m)
    w=[i*(T+1-i)*(5*(T+1)**2+6*i*(T+1-i)) for i in range(1,T+1)]
    d0=[sum(a*b for a,b in zip(w,w[h:])) for h in range(10)]
    diffs=[]
    while d0:
        diffs.append(d0[0]);d0=[b-a for a,b in zip(d0,d0[1:])]
    corr=[]
    for _ in range(T):
        corr.append(diffs[0])
        for j in range(9):diffs[j]+=diffs[j+1]
    for n,want in [(N,517635474272935020532417477945607822526040944),
                   (N-1,-477745099786619832061712666200860416289627216)]:
        val=-3*n*corr[0]+2*sum((n-s-4*hist[n-s-low])*corr[s] for s in range(1,T))
        if val!=want:raise ValueError("unreconciled margin")
        print(n,val)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--upstream",type=Path,default=BASE.parent/"dec04_joint")
    sys.path.insert(0,str(cli.parse_args().upstream))
    from golomb import read_inputs
    data=read_inputs()
    table(data)
    margins(data)
