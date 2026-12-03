"""Independent direct-image verification of rectangular containment over parity classes."""
from pathlib import Path
import hashlib
import itertools
import json
import lzma
import sys

patch=json.loads(Path(__file__).with_name('patch_inputs.json').read_bytes())
if len(sys.argv)>1:
    file=Path(sys.argv[1])/'research/r3_side138_20261126/certificate.json.xz'
    assert hashlib.sha256(file.read_bytes()).hexdigest()=='46489be57d00b0bcbb1da8f73e9dad317ad70ebd1a12e057ffe490f3e8ea5598'
    assert patch==json.loads(lzma.decompress(file.read_bytes()))['patches']
counts=[0,0]
for m,d in itertools.product((11,12,13),(1,2)):
    w=d*(m-2)
    corners=((0,0),(w,0),(w,w))
    axis=[]; skew=[]
    rows=[tuple(row) for row in patch if row[0]==m and d%row[-1]==0]
    if m==13:
        rows += [(m,-1,s,x,y,1) for s in (16,17,18) for x,y in itertools.product(range(s-11),repeat=2)]
    for _,cut,s,ox,oy,st in rows:
        for p,q,r in itertools.permutations(corners):
            ex=tuple((j-i)//w for i,j in zip(p,q))
            ey=tuple((j-i)//w for i,j in zip(q,r))
            image=[tuple(p[k]+d//st*((i-ox)*ex[k]+(j-oy)*ey[k]) for k in (0,1))
                   for i,j in itertools.product(range(s),repeat=2)]
            x,y=zip(*image)
            item=(min(x),max(x),min(y),max(y),cut+1)
            if ex[0]*ex[1]==0 and ey[0]*ey[1]==0:
                if cut>=0: axis.append(item)
            else:
                skew.append(item)
    floor={11:3,12:10,13:13}[m]
    axis.extend([(-7*d,w,-7*d,w,floor),(0,w+7*d,0,w+7*d,floor)])
    for x,z,y,t,f in skew:
        dx=z-x;dy=t-y
        pad=max(abs(dx-dy)-1,0)
        for a in range(pad+1):
            lx=x-a*(dy>dx); rx=z+(pad-a)*(dy>dx)
            ly=y-a*(dx>dy); ry=t+(pad-a)*(dx>dy)
            threshold=f or 13
            assert threshold<={11:3,12:6,13:11}[m] or any(
                lx<=l<=r<=rx and ly<=b<=u<=ry and c>=threshold
                for l,r,b,u,c in axis)
            counts[f==0]+=1
print('Covered minimal footprints:',*counts)
