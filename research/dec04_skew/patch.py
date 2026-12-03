"""Transfer archived empty-patch inequalities by affine permutations of triangle vertices."""
import numpy as np
import itertools
import json
import lzma
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

def main(root,n=137):
    sys.path.insert(0,str(root/'research/r3_exact_20261202/upper/consumer'))
    from transfer import square_transfer
    folder=root/'research/r3_side138_20261126'
    cert=square_transfer(json.loads(lzma.decompress((folder/'certificate.json.xz').read_bytes())),n)
    total=Counter()
    levels=Counter()
    @cache
    def bounds(m,d):
        out=[]
        entries=list(cert['patches'])
        if m==13:
            entries.extend((13,-1,s,x,y,1) for s in (16,17,18) for x,y in itertools.product(range(s-11),repeat=2))
        for order,cut,side,ox,oy,st in entries:
            if order!=m or d%st:
                continue
            unit=d//st
            local=d*(m-2)
            for pi in itertools.permutations(range(3)):
                points=[]
                for i,j in itertools.product((0,side-1),repeat=2):
                    x=unit*(i-ox);y=unit*(j-oy)
                    bary=(x-y,y,local-x)
                    a,b,c=[bary[k] for k in pi]
                    points.append((a+b,b))
                xs,ys=zip(*points)
                box=(-min(xs),n-1-max(xs),-min(ys),n-1-max(ys))
                out.append((pi[0]==0,box,cut+1))
        return out
    @cache
    def floors(m,d,bx,by):
        has_skew_profile=False
        old=new={11:3,12:6,13:11}[m]
        # Historical straight-square clearance bound for orders 12/13.
        t=n-1-(m-2)*d
        if max(min(bx,by),min(t-bx,t-by))>=7*d:
            old=new={11:3,12:10,13:13}[m]
        for straight,(lx,ux,ly,uy),f in bounds(m,d):
            if lx<=bx<=ux and ly<=by<=uy:
                if not straight and f==0: has_skew_profile=True
                if straight: old=max(old,f)
                new=max(new,f)
        return old,new,has_skew_profile
    for r in cert['rules']:
        m,d=r['order'],r['dilation']
        if m not in (11,12,13):
            continue
        for x,y in r['translations_xy']:
            a,b,h=floors(m,d,x,y)
            if m==13 and a<=12 and h: total['profile',d]+=2
            levels[m,d,a,b]+=2
            if b>a:
                total[m,d]+=2
    dominance=Counter()
    for m in (11,12,13):
        for d in (1,2):
            w=(m-2)*d
            axis=[(q,f) for straight,q,f in bounds(m,d) if straight and f>0]
            # q describes feasible origins. Inclusion is reversed from physical footprints.
            clear_floor={11:3,12:10,13:13}[m]
            axis.extend([((7*d,n-1-w,7*d,n-1-w),clear_floor),
                         ((0,n-1-w-7*d,0,n-1-w-7*d),clear_floor)])
            for straight,q,f in bounds(m,d):
                if straight: continue
                kind='empty' if f>0 else 'profile'
                target=f if f>0 else 13
                dominated=target<={11:3,12:6,13:11}[m] or any(
                    F>=target and a<=q[0] and b>=q[1] and c<=q[2] and e>=q[3]
                    for (a,b,c,e),F in axis)
                dominance[kind,'dominated' if dominated else 'exception']+=1
                lx,rx,ly,ry=q[0],n-1-w-q[1],q[2],n-1-w-q[3]
                delta=lx+rx-ly-ry
                # The four normalized margins of a square have axis sums differing by <=1.
                pad=max(abs(delta)-1,0)
                for left in range(pad+1):
                    xx,rr,yy,ss=lx,rx,ly,ry
                    if delta>1: yy+=left; ss+=pad-left
                    if delta< -1: xx+=left; rr+=pad-left
                    ok=target<={11:3,12:6,13:11}[m] or any(
                        F>=target and a<=xx and n-1-w-b<=rr and c<=yy and n-1-w-e<=ss
                        for (a,b,c,e),F in axis)
                    dominance[kind,'square_domination' if ok else 'square_exception']+=1
    counts=Counter()
    for m in (11,12,13):
        for d in range(1,(n-1)//(m-2)+1):
            span=n-1-d*(m-2)
            x,y=np.indices((span+1,span+1))
            clear=np.maximum(np.minimum(x,y),np.minimum(span-x,span-y))>=7*d
            old=np.where(clear,{11:3,12:10,13:13}[m],{11:3,12:6,13:11}[m])
            new=old.copy()
            skew=np.zeros_like(old,dtype=bool)
            for straight,(lx,ux,ly,uy),f in bounds(m,d):
                sl=np.s_[max(lx,0):max(0,ux+1),max(ly,0):max(0,uy+1)]
                if straight: old[sl]=np.maximum(old[sl],f)
                new[sl]=np.maximum(new[sl],f)
                if not straight and f==0: skew[sl]=True
            counts['all_placements']+=old.size
            counts['strictly_raised_floor']+=int((new>old).sum())
            if m==13:
                counts['m13_newly_profile_eligible_skew_placement']+=int((skew&(old<=12)).sum())
    print(json.dumps(dict(footprint_dominance={str(k):v for k,v in sorted(dominance.items())},all_origin_grid=dict(counts),active_placements_scanned=sum(levels.values()),placements_with_strictly_higher_cardinality_floor={str(k):v for k,v in sorted(total.items())},
            transitions=[[*k,v] for k,v in sorted(levels.items()) if k[2]!=k[3]]),indent=2))
if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
