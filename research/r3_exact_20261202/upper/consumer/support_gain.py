"""Direct pricing for one local T14 support-complement floor and all its orientations."""
import importlib.util, json, lzma
from fractions import Fraction
from math import ceil
from transfer import UP,HERE,square_transfer
from itertools import accumulate

SUPPORT=[272,276,280,284,288,292,296,300,301,324,327,330,350,360,361,362]
def solve(inside,outside,rhs):
    # Positive weights allow exactly 15 entries when rhs <= 15 and capacities suffice.
    a=[0,*accumulate(sorted(inside))]; b=[0,*accumulate(sorted(outside))]
    return min(a[15-j]+b[j] for j in range(rhs,16))
def run():
    s=importlib.util.spec_from_file_location('upstream',UP/'verify.py')
    v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
    cert=square_transfer(v.read_json(UP/'certificate.json.xz'),137)
    corners,keys,kis,reflect,perms=v.build_phys_geom(14)
    assert [(x+1,y,j) for j,x,y,*rest in corners]==[(x,y,d) for x in range(1,14) for y in range(x) for d in range(1,14-x)]
    sets={frozenset(perm[i] for i in SUPPORT) for perm in perms}
    groups=v.directional_rays(14,corners); totals={4:0,5:0,6:0}; changed=totals.copy()
    baseline=0; rules=0
    for rule in cert['rules']:
        if rule['order']!=14:continue
        rules+=1
        w=rule['weights'];w=([w[i] for i in kis] if rule['sym'] else w)
        ray=max(ceil(bnd*min(Fraction(a,b) for a,b in zip(w,price))) for price,bnd in groups)
        orig=max(ray,sum(sorted(w)[:15]))
        mult=len(rule['translations_xy'])*2
        baseline+=orig*mult
        for rhs in totals:
            val=max(solve([w[i] for i in inds],[a for i,a in enumerate(w) if i not in inds],rhs) for inds in sets)
            gain=max(0,val-orig)
            totals[rhs]+=gain*mult
            changed[rhs]+=gain>0
    tr=json.loads((HERE/'transfer137.json').read_text())
    assert baseline==sum(a for m,d,a in tr['unconditional_scores_by_order_dilation'] if m==14)
    return {'T14_rules':rules,'baseline_J_T14':baseline,'distinct_support_images':len(sets),
            'direct_J_gain_by_rhs':totals,'improved_rules_by_rhs':changed,
            'scope':'best one-image lift after joint cardinality floor per vector; no repacking or reoptimization'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
