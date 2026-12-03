import sys,os,json,pickle,gzip
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'research/r3_exact_20261202/upper/consumer'))
from transfer import UP,square_transfer
py=(UP/'verify.py').read_text()
start=py.index('            # Verifier 1: explicit evaluation on both')
end=py.index('    cap_phys = 0',start)
seg=py[start:py.index('            J_phys += fl1',start)]
py=py[:start]+seg+'            fls.append(fl1)\n            J_phys+=2*fl1\n    return J_phys\n'+py[end:]
ctx=dict(__file__=str(UP/'verify.py'),__name__='model',fls=[])
exec(compile(py,str(UP/'verify.py'),'exec'),ctx)
c=square_transfer(ctx['read_json'](UP/'certificate.json.xz'),137)
dest=Path('input_cache.json')
dest.write_text(json.dumps(c))
J=ctx['verify_certificate'](dest)
assert J==979535174654
Path('floors.json').write_text(json.dumps(ctx['fls']))
print('floors',len(ctx['fls']),J)

import json,lzma,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'research/r3_exact_20261202/upper/consumer'))
from caps import literal_upper,HERE
from groups import charge_arrays
sys.path.insert(0,str(root/'research/r3_side138_20261126'))
from verify import build_phys_geom
n=137
def read(name):return json.loads((HERE/name).read_text())
tr=read('ten137.json');tier=dict(zip(map(tuple,tr['tiers']),tr['combined_t']))
N=sum(k*k for k in range(1,n))
offset=np.array([0]+[sum((n-h)**2 for h in range(1,d)) for d in range(1,n)])
save=Path.cwd()
cert=json.loads((save/'input_cache.json').read_text())
floors=iter(json.loads((save/'floors.json').read_text()))
z=charge_arrays(N,offset)
raw=np.zeros(N,dtype=np.int64)
caps=read('caps137.json');cost,res=literal_upper(raw,{tuple(p[:3]):p[3] for p in caps['prices']},None)
res*=16;res-=16*z
const=16*(cost-read('lines137.json')['total_saving']+int(z.sum()))
J=[];lengths=[0];t=[];idfile=(save/'ids.bin').open('wb');wtfile=(save/'wt.bin').open('wb')
for rule in cert['rules']:
 m,d=rule['order'],rule['dilation'];L=n-1-d*(m-2)
 corners,keys,kis,flip,_=build_phys_geom(m)
 w=np.array(rule['weights'],np.int32)
 if rule['sym']:w=w[kis]
 h,x,y=np.array([e[:3] for e in corners]).T*d
 k=offset[h]+x*(n-h)+y
 rw=w[flip]; allw=np.concatenate((w,rw));wi=np.flatnonzero(allw);ws=allw[wi]
 theta=tier.get((m,d),16)
 for bx,by in rule['translations_xy']:
  fl=2*next(floors)
  idx=np.concatenate((k+bx*(n-h)+by,k+(L-by)*(n-h)+L-bx))[wi]
  order=np.argsort(idx)
  ids=idx[order];weights=ws[order]
  mask=np.r_[0,np.flatnonzero(ids[1:]!=ids[:-1])+1]
  ids=ids[mask];weights=np.add.reduceat(weights,mask)
  res[ids]+=weights*theta
  ids.astype(np.int32).tofile(idfile);weights.astype(np.int32).tofile(wtfile)
  J.append(fl);t.append(theta);lengths.append(len(ids)+lengths[-1])
idfile.close();wtfile.close()
np.array(t,np.int32).tofile(save/'theta.bin');np.array(J,np.float64).tofile(save/'j.bin');np.array(lengths,np.int32).tofile(save/'end.bin');res.astype(np.float64).tofile(save/'res.bin')
start=np.dot(np.array(J,np.int64),t)-const-res.clip(min=0).sum()
assert start==tr['final_margin_numerator'],(start,tr['final_margin_numerator'],cost)
print(lengths[-1],N,const,start)
