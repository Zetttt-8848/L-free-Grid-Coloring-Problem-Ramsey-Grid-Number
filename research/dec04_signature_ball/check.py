"""Check distance two in independent two-scale signature coordinates over F3."""
from itertools import product
from pathlib import Path
import hashlib
import json
import sys
import numpy as np


def inverse_basis(n):
    # U, then boundary of V, then four gauges pinning the kernel.
    coords = [(d,i,j) for d in (1,2)
              for i,j in product(range(n-d),repeat=2)
              if d==1 or max(i,j)==n-3]
    m=n*n
    mat=np.zeros((m,m),np.int16)
    for k,(d,i,j) in enumerate(coords):
        mat[k,[n*i+j,n*(i+d)+j,n*i+j+d]]=1
    for k,p in enumerate([0,n,n*(n-1)+n-2,m-1],start=len(coords)):
        mat[k,p]=1
    aug=np.column_stack((mat,np.eye(m,dtype=np.int16)))
    for k in range(m):
        piv=k+np.flatnonzero(aug[k:,k])[0]
        aug[[k,piv]]=aug[[piv,k]]
        aug[k]=aug[k]*aug[k,k] % 3
        scale=aug[:,k].copy()
        scale[k]=0
        active=np.flatnonzero(scale)
        aug[active]=(aug[active]-scale[active,None]*aug[k]) % 3
    basis=aug[:,m:]
    assert np.array_equal(mat@basis % 3,np.eye(m,dtype=np.int16))
    return coords,basis[:,:len(coords)].T


def bits(values):
    return [int.from_bytes(np.packbits(values==t,bitorder='little').tobytes(),'little') for t in range(9)]


def check(path):
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    data=json.loads(raw)['grid']
    seed=np.array(data[::-1],dtype=np.int16).ravel()
    n=len(data)
    assert n==21 and set(seed)=={0,1,2}
    coords,basis=inverse_basis(n)
    m=len(coords)
    # Both signs for each independent mutation, and one zero mutation.
    moves=np.concatenate([basis,(-basis)%3,np.zeros((1,n*n),np.int16)])
    edges=np.array([(i*n+j,(i+d)*n+j,i*n+j+d)
                    for d in range(1,n) for i,j in product(range(n-d),repeat=2)
                    if (d,i,j)!=(1,n-2,n-2)])
    o,x,y=edges.T
    h=(moves[:,x]-moves[:,o]).astype(np.int8)
    v=(moves[:,y]-moves[:,o]).astype(np.int8)
    right=[bits(((-dx)%3)*3+(-dy)%3) for dx,dy in zip(h,v)]
    result=[]
    weights=np.count_nonzero(basis,axis=1)
    best_by_radius=[len(o)]*3
    zero=np.full(3,0,dtype=np.int64)
    tested=np.full(3,0,dtype=np.int64)
    for b in range(3):
        i,j=np.indices((n,n))
        grid=seed+b*(i-j).ravel()
        dx0=grid[x]-grid[o];dy0=grid[y]-grid[o]
        for a in range(len(moves)):
            # Left contrast plus right contrast zero on an L is exactly monochromaticity.
            left=bits(((dx0+h[a])%3)*3+(dy0+v[a])%3)
            partners=([2*m] if a==2*m else [2*m]+list(range(a%m+1,m))+list(range(m+a%m+1,2*m)))
            for c in partners:
                radius=int(a!=2*m)+int(c!=2*m)
                defects=sum((l&r).bit_count() for l,r in zip(left,right[c]))
                best_by_radius[radius]=min(best_by_radius[radius],defects)
                zero[radius]+=defects==0
                tested[radius]+=1
        for ai,ci in ((2*m,2*m),(1,m+2),(2*m-1,2*m),(99,201)):
            trial=grid+moves[ai]+moves[ci]
            direct=int(np.count_nonzero(
                       (((trial[x]-trial[o])%3==0)&((trial[y]-trial[o])%3==0))))
            left=bits(((dx0+h[ai])%3)*3+(dy0+v[ai])%3)
            assert direct==sum((l&r).bit_count() for l,r in zip(left,right[ci]))
    assert tested.tolist()==[3,6*m,6*m*(m-1)]
    print(json.dumps(dict(seed_sha256=hashlib.sha256(raw).hexdigest(), coordinates=m,
        single_move_gauge_fixed_cell_distances=[int(weights.min()),int(weights.max())],
        tested_slope_fibers_by_exact_radius=tested.tolist(),
        proper_slope_fibers_by_exact_radius=zero.tolist(),
        minimum_defects_by_exact_radius=best_by_radius),indent=2))
if __name__=='__main__':
    check(Path(sys.argv[1]))
