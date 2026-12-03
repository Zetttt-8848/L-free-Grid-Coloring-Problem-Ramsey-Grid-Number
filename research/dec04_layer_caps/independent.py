"""Independent sliding-window, Cartesian-tree, and packed integer audit."""
from pathlib import Path
from itertools import accumulate
from bisect import bisect_left,bisect_right
from collections import defaultdict
import sys
from fractions import Fraction as F
from math import isqrt
from importlib.util import spec_from_file_location,module_from_spec
import json,lzma,hashlib

HERE=Path(__file__).resolve().parent
def need(b,msg):
    if not b:raise ValueError(msg)
def refine(previous, levels):
    """Slide each rectangular window one physical position at a time."""
    weights=(2,3,4,6,8,10,12,16,20,25,32,40,50,64,80,100,128,160,200,250,320,400,500,640,800,1000,1280,1600,2000,2500)
    end=len(previous)-1
    multiplicity=[sum(previous[max(0,s-j)] for j in range(levels)) for s in range(end+1)]
    prefix=[0,*accumulate(multiplicity)]
    answer=list(range(end+1))
    for width in weights:
        weighted=0
        for p in range(1,end+1):
            weighted+=(width-1)*multiplicity[p-1]-prefix[p-1]+prefix[max(0,p-width)]
            length=p+width-1
            linear=width*length
            root=(linear+isqrt(linear*linear+8*width*width*length*weighted))//(2*width*width)
            answer[p]=min(answer[p],root)
    for p in range(1,end+1):answer[p]=min(answer[p],answer[p-1]+1)
    for p in range(end-1,-1,-1):answer[p]=min(answer[p],answer[p+1])
    return answer

def component_hull_mass(weights,cap):
    """Integrate capacities via a min-Cartesian tree, splitting at the first minimum."""
    n=len(weights)
    left=[-1]*n
    right=[-1]*n
    path=[]
    for i,w in enumerate(weights):
        prior=-1
        while path and weights[path[-1]]>w:
            prior=path.pop()
        left[i]=prior
        if path:right[path[-1]]=i
        path.append(i)
    root=path[0]
    # Each subtree is one interval throughout the open range above its parent's
    # minimum and up to its own minimum. Equal minima have zero vertical width.
    order=[root];parent_height=[0]*n
    for i in order:
        for j in (left[i],right[i]):
            if j>=0:
                order.append(j);parent_height[j]=weights[i]
    sizes=[0]*n;events=defaultdict(int)
    for i in reversed(order):
        size=1
        if left[i]>=0:size+=sizes[left[i]]
        if right[i]>=0:size+=sizes[right[i]]
        sizes[i]=size
        events[parent_height[i]]+=cap[size]
        events[weights[i]]-=cap[size]
    need(sizes[root]==n,"component-tree coverage")
    prefix=list(accumulate(weights,max))
    suffix=list(accumulate(reversed(weights),max))
    old=0;component_cost=events.pop(0,0);area=0
    for height in sorted(events):
        # Find the first and last lag at or above this exact height.
        hull_size=n-bisect_left(prefix,height)-bisect_left(suffix,height)
        need(0<hull_size<=n,"superlevel hull")
        area+=(height-old)*min(component_cost,cap[hull_size])
        component_cost+=events[height];old=height
    need(component_cost==0,"final component count")
    return F(area,sum(weights))

def block_saving(C,cap,chunk):
    def saturated(n):
        c=cap[n];remaining=n;sizes=[]
        for _ in range(4):
            s=min(remaining,c);sizes.append(s);remaining-=s
        need(remaining==0,"palette histogram")
        return sizes
    anchors=saturated(chunk)
    fringe=sum(s*(s-1)//2 for s in anchors)+sum(cap[:chunk])
    rect=[chunk*cap[t] for t in range(len(C))]
    for t in range(chunk,len(C)):
        core=saturated(t-chunk+1)
        rect[t]=min(rect[t],fringe+sum(a*b for a,b in zip(anchors,core)))
    single=sum(C[t]*(cap[t]-cap[t-1]) for t in range(1,len(C)))
    joint=sum(C[t]*(rect[t]-rect[t-1]) for t in range(1,len(C)))
    return F(chunk*single-joint,sum(C[1:]))

def run():
    ROOT=HERE.parent
    raw=(ROOT/"dec04_joint"/"inputs.json.xz").read_bytes()
    need(hashlib.sha256(raw).hexdigest()=="bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb","input")
    d=json.loads(lzma.decompress(raw))
    spec=spec_from_file_location("mult",ROOT/"dec04_coverage_dual"/"independent.py")
    mult=module_from_spec(spec);spec.loader.exec_module(mult)
    def mat(k):
        return [[F(t) for t in line.split(",")] for line in d["table_ascii"][k].splitlines()]
    G=mat("G");pi=mat("p")[0]
    # Independent correlations directly from the original kernel mixture.
    gi=[[int(a*1048576) for a in row] for row in G]
    gd=20*1048576
    r=[sum(p*F(sum(u*v for u,v in zip(row,row[j:])),gd**2) for row,p in zip(gi,pi)) for j in range(200)]+[0]
    den=int(d["window_denominator"])
    need([int(v)*F(1,den) for v in d["window_correlations"]]==r[:-1],"autocorrelations")
    T=44000;B=2152;BG=16380
    w=[i*(T+1-i)*((T+1)**2+i*(T+1-i)) for i in range(1,T+1)]
    C=mult.convolve(w,w[::-1])[T-1:]
    need(all(a>b>0 for a,b in zip(C,C[1:])),"decreasing quartic")
    sys.path.insert(0,str(ROOT/"dec04_joint"))
    import golomb
    seeds=golomb.verify_small_golomb_seeds(d["gol_seeds"])
    spans=golomb.audit_golomb_spans(seeds,d["gol_wit_c"],d["gol_limit"])
    H=200*B-1
    need(spans[-1]>=H,"Golomb span domain")
    base=[0]+[min(golomb.old_cap(p,False),bisect_right(spans,p-1)-1) for p in range(1,H+1)]
    binary=refine(base,2)
    caps=refine(binary[:T+1],3)
    mass=sum(C[1:])
    theta=F(sum(v*(caps[i]-caps[i-1]) for i,v in enumerate(C[1:],1)),mass)
    db=F(sum(i*v for i,v in enumerate(C)),mass)
    an=[int(v*den) for v in r]
    ac=[(B-t)*an[j]+t*an[j+1] for j in range(200) for t in range(B)]
    s0=sum(ac[1:])
    need(2*s0+ac[0]==den*B*B,"normalization")
    btheta=component_hull_mass(ac[1:],binary)
    chunk=5000
    delta=block_saving(C,caps,chunk)
    hb=F(sum(i*v for i,v in enumerate(ac)),s0)
    def table(path,B):
        f=json.loads(path.read_bytes())
        den_g=4*gd;den_h=2000000*den_g
        norm=F(200*B-1);loss=F(0);paid=F(0);b=B//4
        for side,co in zip((1,-1),f):
            cov=[F(0)]*len(co)
            for row,prob in zip(gi,pi):
                kern=[x for x in row[::side] for _ in range(4)]
                shape=mult.convolve(kern,co)[:len(co)]
                norm+=prob*b*F(sum(x*x-den_h**2 for x in shape),den_h**2)
                shape.extend([den_h]*(len(kern)-1))
                adj=mult.convolve(shape,kern[::-1])[len(kern)-1:]
                for j in range(len(co)):cov[j]+=prob*F(adj[j],den_g*den_h)
            deficit=[max(0,1-x) for x in cov]+[0]
            loss+=F(sum((b+1)*a+(b-1)*c for a,c in zip(deficit,deficit[1:])))/2
            for anchor in range(0,len(co)*b-chunk+1,chunk):
                start=anchor//b
                stop=(anchor+chunk-1)//b+2
                paid+=F((min(deficit[start:stop])*10**6)//1,10**6)
        return norm,loss,paid
    n1,l1,paid1=table(ROOT/"dec04_coverage_dual"/"pooled_filters.json",B)
    n2,l2,paid2=table(ROOT/"dec04_two_lags"/"deep_filters.json",BG)
    for n,sign in ((21927256,1),(21927255,-1)):
        need(n-T-200*B>720*BG,"disjoint ends")
        p=n-db
        K=(2*mass*p-3*n*C[0])/(96*mass)
        part=K-(theta*l1-delta*paid1)/12
        g=(part*part/(p+n1)-K*r[0]/B)/(2-2*r[0]/B)
        mark=g-btheta*(theta*l2-delta*paid2)/24
        q=p-hb+n2
        need(part>0 and 2*part>(p+n1)*r[0]/B,"first slope")
        need(mark>0 and 2*mark>q*r[0]/BG,"second slope")
        val=mark**2-q*(1+(g-1)*r[0]/BG)
        need(sign*val>0,"double-average margin")
        print(n,val)
if __name__=="__main__":run()
