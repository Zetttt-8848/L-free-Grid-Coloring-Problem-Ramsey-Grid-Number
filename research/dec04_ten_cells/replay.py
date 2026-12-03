"""Independent replay of the selected ten-cell inequalities by literal proper assignments."""
import itertools,json,sys
from pathlib import Path
import numpy as np

def main(weights,selected):
    q=np.load(weights); scores=np.vstack([q['res'],q['charges']])
    n=137
    chosen=json.loads(Path(selected).read_text())
    ends=np.cumsum([0]+[(n-d)**2 for d in range(1,n)])
    def decode(idx):
        d=int(np.searchsorted(ends,idx,side='right'))
        x,y=divmod(idx-int(ends[d-1]),n-d)
        return ((x,y),(x+d,y),(x+d,y+d))
    # Normalize the first cell to color zero; all 6 palette permutations preserve channels.
    labels=np.array([(0,)+word for word in itertools.product(range(3),repeat=9)],np.int8)
    used=set();gain=0
    for row in chosen:
        assert len(set(row))==10 and used.isdisjoint(row)
        used.update(row)
        edges=[decode(v) for v in row]
        points=set(itertools.chain.from_iterable(edges))
        assert len(points)==10
        x0,y0=map(min,zip(*points));d=min(b[0]-a[0] for a,b,c in edges)
        assert points=={(x0+d*x,y0+d*y) for x in range(4) for y in range(x+1)}
        index={p:i for i,p in enumerate(sorted(points))}
        cost=np.zeros(len(labels),np.int64);ok=np.ones(len(labels),bool)
        for price,(a,b,c) in zip(row,edges):
            aa,bb,cc=(labels[:,index[p]] for p in (a,b,c))
            ok &= ~((aa==bb)&(aa==cc))
            channel=np.where(aa==bb,1,np.where(bb==cc,2,np.where(aa==cc,3,0)))
            cost+=scores[channel,price]
        assert ok.sum()==5772
        gain+=int(scores[:,row].max(axis=0).sum()-cost[ok].max())
    print('Literal replay:',len(chosen),'disjoint copies; gain numerator',gain)
    assert gain==43268878769
if __name__=='__main__':
    main(sys.argv[1],sys.argv[2])
