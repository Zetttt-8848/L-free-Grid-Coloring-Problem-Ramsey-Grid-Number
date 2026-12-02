"""Direct placement reconstruction, independent of the author's checker code.

Uses archived catalogs as inputs: validity is checked, completeness is NOT.
Counts every selected translation and adds every source L to its literal host
position, without signed-region formulas or interval addition.
"""
import json
import lzma
from math import comb
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent.parent/'boundary_certificates_20261115'
cert = json.loads((root/'triangle_grid_certificate.json').read_text())
catalog = json.loads(lzma.decompress((root/'triangle_grid_catalogs.json.xz').read_bytes()))
N = cert['host']
assert N == 158 and cert['square_patches'] == 2
sources = {}
for m, cutoff in cert['sources']:
    cells = [(x,y) for x in range(1,m) for y in range(x)]
    index = {v:i for i,v in enumerate(cells)}
    edges = [(x,y,d) for x,y in cells for d in range(1,m-x)]
    keys = sorted({(d,*sorted((x-y-1,y,m-x-d-1))) for x,y,d in edges})
    positions = {k:i for i,k in enumerate(keys)}
    matrix = []
    for word in catalog[f'{m}/{cutoff}']:
        assert len(word) == len(cells) and set(word) <= set('012')
        profile = [0]*len(keys)
        for x,y,d in edges:
            colors = {word[index[x,y]], word[index[x+d,y]], word[index[x+d,y+d]]}
            assert len(colors) >= 2
            if len(colors) == 3:
                profile[positions[d,*sorted((x-y-1,y,m-x-d-1))]] += 1
        assert sum(profile) <= cutoff
        matrix.append(profile)
    sources[m] = cutoff, keys, edges, np.array(matrix,dtype=np.int64).reshape(-1,len(keys))

incidence = np.zeros((N,N,N), dtype=np.int64)
J = 0
for rule in cert['rules']:
    m,d,weights,*band = rule
    cutoff,keys,edges,profiles = sources[m]
    Q = N-2-d*(m-2)
    if len(band)==3:
        kind,lo,hi = band
    else:
        kind = 'min'
        lo,hi = band if band else (0,Q//3+1)
    select = min if kind=='min' else max
    translations = [(a,b,Q-a-b) for a in range(Q+1) for b in range(Q-a+1)
                    if lo <= select(a,b,Q-a-b) < hi]
    floors = [(cutoff+1)*min(weights)]
    if len(profiles):
        floors.append(int((profiles @ np.array(weights,dtype=np.int64)).min()))
    floor = min(floors)
    J += len(translations)*floor
    if m==13:
        for a,b,c in translations:
            fits = False
            for side,ox,oy in [(17,5,0),(17,5,0),(18,0,0),(18,6,6)]:
                xx,yy = 1+a+b-d*ox, b-d*oy
                fits |= 0<=xx and 0<=yy and xx+(side-1)*d<N and yy+(side-1)*d<N
            if fits:
                J += max(0,12*min(weights)-floor)
    t = np.array(translations,dtype=np.int64).reshape(-1,3)
    if not len(t):
        continue
    weight = dict(zip(keys,weights))
    for x,y,j in edges:
        a,b,c = x-y-1,y,m-x-j-1
        w = weight[j,*sorted((a,b,c))]
        incidence[d*j,t[:,0]+d*a,t[:,1]+d*b] += w

U = comb(N,2)-(N-1)+(N-1)//3
scores = np.concatenate([incidence[h,a,:N-h-1-a]
                         for h in range(1,N-1) for a in range(N-h-1)])
assert len(scores)==comb(N,3)
V = sum(map(int,np.partition(scores,len(scores)-U)[-U:]))
result = dict(host=N,lower=J,upper=V,margin=J-V,rainbow_ceiling=U,
              catalog_completeness_checked=False)
assert J==12042897554784301 and V==12013455799646260
assert J-V == cert['margin']
print(json.dumps(result,indent=2))
