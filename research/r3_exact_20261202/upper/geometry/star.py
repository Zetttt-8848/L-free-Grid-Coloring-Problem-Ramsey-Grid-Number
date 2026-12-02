"""Enumerate Pasch configurations of physical directed Ls and the equality neighborhood."""
import json
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[2]

def problem():
    cells = [(x,y) for x in range(1,14) for y in range(x)]
    edges = [((x,y),(x+d,y),(x+d,y+d)) for x,y in cells for d in range(1,14-x)]
    n = len(edges)
    masks = []
    floors = []
    for m in [11,12,13]:
        for a in range(15-m):
            for b in range(15-m-a):
                c = 14-m-a-b
                masks.append(sum(1<<i for i,((x,y),(z,_),_) in enumerate(edges)
                                 if x-y-1>=a and y>=b and 13-z>=c))
                floors.append({11:7,12:10,13:13}[m])
    masks.append(masks[-1] & masks[-2] & masks[-3])
    floors.append(7)
    seed0 = json.loads((RESEARCH/'kimi_r3_r4_20261201_round4/results/support_candidate.json').read_text())
    seed = set(seed0['selected_l_indices'])
    return cells,edges,masks,floors,seed

def stars(edges):
    """Fix one star; each of its cells is shared with a different other star."""
    thru = defaultdict(set)
    for i,e in enumerate(edges):
        for v in e: thru[v].add(i)
    sets = list(map(set,edges))
    for i,(p,q,r) in enumerate(edges):
        for j in thru[p]:
            if j<=i:continue
            for k in thru[q]:
                if k<=i or len(sets[j] & sets[k])!=1:continue
                for l in thru[r]:
                    if l<=i or len(sets[j] & sets[l])!=1 or len(sets[k] & sets[l])!=1:continue
                    if len(sets[i]|sets[j]|sets[k]|sets[l])==6:
                        yield tuple(sorted((i,j,k,l)))

def eligible(b, masks, floors):
    return all((b&m).bit_count()>=v for m,v in zip(masks[:-1],floors[:-1])) and (b&masks[-1]).bit_count()==7

def ids(mask):
    while mask:
        bit=mask & -mask
        yield bit.bit_length()-1
        mask-=bit

def main():
    cells,edges,masks,floors,seed=problem()
    families=sorted(stars(edges))
    if len(set(families)) != len(families):raise ValueError("duplicate stars")
    star_masks=[sum(1<<i for i in t) for t in families]
    w0=''.join(json.loads((RESEARCH/'boundary_certificates_20261115/triangle_literal_examples.json').read_text())['14'])
    cmap=dict(zip(cells,w0))
    distinct=[len({cmap[v] for v in e}) for e in edges]
    wmask=sum(1<<i for i,c in enumerate(distinct) if c==3)
    if 1 in distinct or wmask.bit_count()!=17 or any((wmask&m).bit_count()==3 for m in star_masks):
        raise ValueError('W0 color control')
    regions=Counter()
    for vals in product(range(3), repeat=6):
        starsig=[len({vals[v] for v in inds}) for inds in [(0,1,2),(0,3,4),(1,3,5),(2,4,5)]]
        if 1 not in starsig:regions[starsig.count(3)]+=1
    if regions[3]:raise ValueError('K4 counterexample')
    layers=Counter()
    details=[]
    bm=sum(1<<i for i in seed)
    all_swaps=[(None,None)]+[(x,y) for x in sorted(seed) for y in range(len(edges)) if y not in seed]
    for x,y in all_swaps:
        s=bm if x is None else bm^(1<<x)^(1<<y)
        if not eligible(s,masks,floors):continue
        violations=[k for k,m in enumerate(star_masks) if (s&m).bit_count()==3]
        layers[len(violations)]+=1
        details.append([x,y,families[violations[0]] if violations else None])
    result={'total_supports':len(all_swaps),'eligible':len(details),'templates':len(families),
            'violations_histogram':dict(sorted(layers.items())),'proper_K4_assignments_by_rainbows':dict(sorted(regions.items())),
            'eligible_swaps_and_first_obstruction':details, 'templates_lex':families}
    (HERE/'stars.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print({k:v for k,v in result.items() if k not in ['templates_lex','eligible_swaps_and_first_obstruction']})
if __name__=='__main__':main()
