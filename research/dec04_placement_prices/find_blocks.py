import sys
from pathlib import Path
import numpy as np
r=Path.cwd()
sys.path.insert(0,str((Path(sys.argv[1]).resolve()/'research/r3_exact_20261202/upper/consumer')))
from groups import charge_arrays
n=137
def load(name,dtype):return np.fromfile(r/(name+'.bin'),dtype)
theta=load('smooth_theta','<i4')
t=load('theta','<i4')
offset=[0]+[sum((n-h)**2 for h in range(1,d)) for d in range(1,n)]
weights=load('res','<f8').astype(np.int64)+16*charge_arrays(len(load('res','<f8')),offset)
I=np.memmap(r/'ids.bin',dtype='int32',mode='r');W=np.memmap(r/'wt.bin',dtype='int32',mode='r')
ptr=load('end','int32')
for i,dt in enumerate(theta-t):
 if dt:
  ix=slice(ptr[i],ptr[i+1]);weights[I[ix]]+=W[ix].astype(np.int64)*dt
a=np.flatnonzero(weights>0);steps=np.searchsorted(offset[1:],a,side='right')
q=a-np.array(offset)[steps];x=q//(n-steps);y=q%(n-steps)
v=np.stack((x*n+y,(x+steps)*n+y,(x+steps)*n+y+steps),axis=1)


from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import itertools
nbr=[[] for _ in range(n*n)]
for k in range(len(a)):
 for i,j in ((0,1),(1,2),(0,2)):
  u,w=map(int,(v[k,i],v[k,j]));p=int(weights[a[k]]);nbr[u].append((p,w));nbr[w].append((p,u))
def eid(u,w):
 x,y=divmod(u,n);z,t=divmod(w,n)
 if x>z or (x==z and y>t):return eid(w,u)
 if x==z:
  d=t-y
  if x<d:return None
  x-=d
 elif y==t:
  d=z-x
  if y+d>=n:return None
 elif z-x==t-y:d=z-x
 else:return None
 return offset[d]+(n-d)*x+y
blocks={}
for u,edges in enumerate(nbr):
 for (ap,v1),(bp,v2) in itertools.combinations(sorted(edges,reverse=True)[:7],2):
  e=eid(v1,v2);p=ap+bp+(0 if e is None else int(weights[e]))
  if p>0:blocks[tuple(sorted((u,v1,v2)))]=p
 for p,w in edges:
  if u<w:blocks[(u,w)]=p
for k in range(len(a)):blocks[tuple(sorted(map(int,v[k])))]=3*int(weights[a[k]])
vs=list(blocks);ps=np.array(list(blocks.values()));cols=[];ids=[]
for i,ls in enumerate(vs):
 for u in ls:cols.append(i);ids.append(u)
A=coo_matrix((np.ones(len(cols)),(ids,cols)),shape=(n*n,len(vs))).tocsc()
print('option count',len(vs),flush=True)
res=linprog(-ps/1e8,A_ub=A,b_ub=np.ones(n*n),bounds=(0,None),method='highs',options={'time_limit':90})
if res.success:
 print('LP',-res.fun*1e8,flush=True)
 best=0;rng=np.random.default_rng(1024)
 for k in range(30):
  order=np.argsort(-ps*(0.02+res.x)**0.45*(rng.uniform(.85,1.15,len(ps)) if k else 1))
  seen=set();chosen=[];s=0
  for i in order:
   if seen.isdisjoint(vs[i]):
    chosen.append(int(i));seen.update(vs[i]);s+=int(ps[i])
  if s>best:
   best=s;print(k,s,'required',1870815198018,flush=True)
   (r/'triples.json').write_text(__import__('json').dumps([vs[i] for i in chosen]))
  if s>1870815198018:break
