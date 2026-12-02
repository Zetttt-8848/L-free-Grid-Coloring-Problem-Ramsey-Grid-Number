"""Exact joint price test. Check the 15 cheapest corners, using reproducible tie-breaking."""
import itertools,json,lzma
from pathlib import Path
from transfer import HERE,UP
from support_gain import SUPPORT
def run():
    geometry=[(h,x-y-1,y,13-x-h) for x in range(1,14) for y in range(x) for h in range(1,14-x)]
    idx={pair:i for i,pair in enumerate(geometry)}
    images=set()
    for perm in itertools.permutations(range(3)):
        images.add(frozenset(idx[(geometry[i][0],*(geometry[i][p+1] for p in perm))] for i in SUPPORT))
    assert len(images)==6
    ks=[(h,*sorted((a,b,c))) for h,a,b,c in geometry]; keyid={v:i for i,v in enumerate(sorted(set(ks)))}
    rules=json.loads(lzma.decompress((UP/'certificate.json.xz').read_bytes()))['rules'];tot=0;dist={};worst=15
    for rule in rules:
        if rule['order']!=14:continue
        tot+=1;w=rule['weights']
        if rule['sym']:w=[w[keyid[t]] for t in ks]
        subset=set(sorted(range(len(w)),key=lambda i:(w[i],i))[:15])
        assert sum(w[i] for i in subset)==sum(sorted(w)[:15])
        clear=min(len(subset-img) for img in images)
        dist[clear]=dist.get(clear,0)+1;worst=min(worst,clear)
    return dict(T14_rules=tot,distinct_images=6,histogram_of_minimum_off_support_among_six=dist,
                min_off_support_among_all_rules_and_images=worst,
                joint_direct_gain_for_rhs_4=(0 if worst>=4 else 'UNDECIDED'),
                scope='Cardinality floor 15 intersected with all six off-support inequalities only; cheapest subset supplied by stable index tie-breaking.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
