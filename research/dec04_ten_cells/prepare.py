"""Enumerate literal local colorings and prepare prices for all-translation search."""
import sys,itertools,json
from pathlib import Path
import numpy as np

def main(weights,out):
    data=np.load(weights)
    q=np.vstack([data['res'],data['charges']]).T
    (q.max(axis=1)[:,None]-q).astype('<f8').tofile(out/'reg.bin')
    cells=[(x,y) for x in range(4) for y in range(x+1)]
    edges=[[cells.index(z) for z in ((x,y),(x+h,y),(x+h,y+h))]
           for x,y in cells for h in range(1,4-x)]
    colors=np.array(list(itertools.product(range(3),repeat=10)),dtype=np.int8)
    a,b,c=(colors[:,np.asarray(edges)[:,k]] for k in range(3))
    ok=~((a==b)&(b==c)).any(axis=1)
    signatures=np.unique(((a==b)+2*(b==c)+3*(a==c))[ok],axis=0)
    assert len(signatures)==2850 and ok.sum()==17316
    assert all(not np.any(np.all(signatures==k,axis=1)) for k in range(4))
    signatures.astype('uint8').tofile(out/'t5pat.bin')
if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
