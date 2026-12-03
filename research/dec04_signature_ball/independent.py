"""Independent decoder and direct literal witness scan at radius <= 2."""
import itertools
import json
from pathlib import Path
import sys
import numpy as np

def check(file):
    g=np.array(json.loads(file.read_bytes())['grid'][::-1],dtype=np.int16)
    n=g.shape[0]
    coords=[(d,i,j) for d in (1,2) for i,j in itertools.product(range(n-d),repeat=2)
            if d==1 or i==n-3 or j==n-3]
    count=len(coords)
    shape=(n,n,count)
    u=np.zeros(shape,dtype=np.int16)
    v=u.copy()
    for k,(d,i,j) in enumerate(coords):
        (u if d==1 else v)[i,j,k]=1
    for i in reversed(range(n-3)):
        for j in reversed(range(n-3)):
            v[i,j]=(u[i,j]+u[i+2,j]+u[i,j+2]-v[i+1,j]-v[i,j+1])%3
    val=np.zeros(shape,dtype=np.int16)
    def extend(i,j):
        val[i+2,j]=(u[i,j+1]-u[i,j]-u[i+1,j]-v[i,j]-val[i,j]-val[i+1,j])%3
    for i in range(n-2):
        extend(i,0)
    for j in range(n-1):
        val[:-1,j+1]=(u[:-1,j]-val[:-1,j]-val[1:,j])%3
        if j+1<=n-3: extend(n-3,j+1)
    for k,(d,i,j) in enumerate(coords):
        actual=(val[i,j]+val[i+d,j]+val[i,j+d])%3
        assert np.count_nonzero(actual)==1 and actual[k]==1
    basis=val.reshape(n*n,count).T
    moves=np.vstack((basis,-basis,np.zeros(n*n,dtype=np.int16)))
    edges=[(i*n+j,(i+d)*n+j,i*n+j+d) for d in range(1,n)
           for i,j in itertools.product(range(n-d),repeat=2) if (d,i,j)!=(1,n-2,n-2)]
    # Visit seed defects early. Checking stops as soon as each trial has a
    # literal monochromatic witness. No coupon, objective or bitset is used.
    o,x,y=np.array(edges).T
    i,j=np.indices((n,n)); checked=0
    for slope in range(3):
        initial=(g+slope*(i-j)).ravel()
        for a,move in enumerate(moves):
            grid=initial+move
            order=np.argsort(((grid[o]-grid[x])%3!=0)|((grid[o]-grid[y])%3!=0),kind='stable')
            partners=([2*count] if a==2*count else
                      [2*count,*range(a%count+1,count),*range(count+a%count+1,2*count)])
            live=np.array(partners,dtype=np.int32)
            checked+=len(live)
            for chunk in range(0,len(order),32):
                z=order[chunk:chunk+32]; A,B,C=o[z],x[z],y[z]
                rows=moves[live]
                first=(grid[A]+rows[:,A])%3
                bad=(first==(grid[B]+rows[:,B])%3)&(first==(grid[C]+rows[:,C])%3)
                live=live[~bad.any(axis=1)]
                if len(live)==0:break
            assert len(live)==0
    print('Literal monochromatic witnesses in every one of',checked,'slope cases')

if __name__=='__main__':
    check(Path(sys.argv[1]))
