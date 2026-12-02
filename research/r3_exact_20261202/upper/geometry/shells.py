"""Independently enumerate the two-swap shell, using row-major gap-type partitions."""
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from star import HERE, problem, stars

def main():
    _,edges,masks,floors,seed=problem()
    star_masks=[sum(1<<i for i in t) for t in stars(edges)]
    t10=[sum(1<<i for i,((x,y),(z,_),_) in enumerate(edges) if x-y-1>=a and y>=b and 13-z>=4-a-b)
         for a in range(5) for b in range(5-a)]
    category={}
    for i,((x,y),(z,_),_) in enumerate(edges):
        miss=tuple(j for j,g in enumerate((x-y-1,y,13-z)) if g==0)
        category[i]=miss
    pool=[i for i,cat in category.items() if len(cat)<=1]
    cats=defaultdict(list)
    for i in pool:cats[category[i]].append(i)
    additions=defaultdict(list)
    for i,j in itertools.combinations(sorted(set(pool)-seed),2):
        additions[tuple(sorted((category[i],category[j])))].append((i,j))
    counts=Counter()
    b0=sum(1<<i for i in seed)
    survivor=None
    def analyze(b):
        if any((b&m).bit_count()<f for m,f in zip(masks[:16],floors[:16])):return False
        star_ok=not any((b&m).bit_count()==3 for m in star_masks)
        t10_ok=all(b&m for m in t10)
        counts[(star_ok,t10_ok)]+=1
        return star_ok and t10_ok
    for p,q in itertools.combinations(sorted(seed),2):
        key=tuple(sorted((category[p],category[q])))
        base=b0^(1<<p)^(1<<q)
        for i,j in additions[key]:
            b=base|(1<<i)|(1<<j)
            if analyze(b) and survivor is None:survivor=sorted((seed-{p,q})|{i,j})
    shell=dict(counts)
    shell_witness=survivor
    counts.clear()
    rng=random.Random(20261202)
    broad=None
    for it in range(100000):
        chosen=sorted(rng.sample(cats[()],7)+sum((rng.sample(cats[(j,)],3) for j in range(3)),[]))
        b=sum(1<<i for i in chosen)
        if analyze(b) and broad is None:broad=chosen
    def records(count):
        return [{'no_three_star':s,'T10_floors':t,'count':v} for (s,t),v in sorted(count.items())]
    result={'radius_two':records(shell),'radius_two_first_survivor':shell_witness,
            'samples_with_replacement':100000,'sample_results':records(counts),'sample_first_survivor':broad}
    (HERE/'shells.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main()
