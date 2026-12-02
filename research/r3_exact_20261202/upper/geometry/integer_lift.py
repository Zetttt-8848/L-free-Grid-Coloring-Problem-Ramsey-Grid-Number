"""Reprice inherited integer extension alternatives at fixed side-137 weights."""
import json
import sys
import importlib.util
from collections import Counter
from fractions import Fraction
from math import ceil
from itertools import accumulate
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'consumer'))
from transfer import UP,square_transfer

TABLE={11:{3:20,4:19,5:17,6:17},12:{6:19,7:18,8:17,9:17},13:{11:19,12:17}}
def main():
    spec=importlib.util.spec_from_file_location('pinned',UP/'verify.py')
    v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
    cert=square_transfer(v.read_json(UP/'certificate.json.xz'),137)
    old=0;lift=0; changed=[]
    for m in range(14,19):
        corners,keys,kis,refl,perms=v.build_phys_geom(m)
        rays=v.directional_rays(m,corners)
        buckets=[]
        for s,tab in TABLE.items():
            for a in range(m-s+1):
                for b in range(m-s-a+1):
                    dx=a+b;dy=b
                    inside={i for i,(d,x,y,*_) in enumerate(corners)
                            if dx<=x and dy<=y and y-dy<=x-dx and x+d-dx<=s-2}
                    if len(inside)!=s*(s-1)*(s-2)//6:raise ValueError('subtriangle')
                    buckets.append((s,dx,dy,list(inside),[i for i in range(len(corners)) if i not in inside]))
        for idx,r in enumerate(cert['rules']):
            if r['order']!=m:continue
            mult=2*len(r['translations_xy'])
            w=r['weights'];w=[w[i] for i in kis] if r['sym'] else w
            if min(w)<0:raise ValueError('negative costs')
            base=max(sum(sorted(w)[:m+1]),max(ceil(bnd*min(Fraction(a,b) for a,b in zip(w,price))) for price,bnd in rays))
            best=base;win=None
            for s,x,y,ins,outs in buckets:
                tab=TABLE[s]
                a=[0,*accumulate(sorted(w[i] for i in ins))]
                b=[0,*accumulate(sorted(w[i] for i in outs))]
                # For k >= max(max(table)+1,m+1) outside requirement is zero;
                # larger k cannot decrease the nonnegative inside cost.
                val=min(a[k]+b[max(0,max(m+1,tab.get(k,0))-k)] for k in range(min(tab),max(m+1,max(tab)+1)+1))
                if val>best:best=val;win=[s,x,y]
            if best>base:changed.append(dict(index=idx,order=m,subtriangle=win,old=base,new=best,multiplicity=mult,gain=mult*(best-base)))
            old+=base*mult;lift+=(best-base)*mult
    print('rules improved',len(changed),'old',old,'increment',lift)
    (HERE/'integer_lift.json').write_text(json.dumps(dict(old=old,increment=lift,improved_rules=changed),indent=2)+'\n')
if __name__=='__main__':main()
