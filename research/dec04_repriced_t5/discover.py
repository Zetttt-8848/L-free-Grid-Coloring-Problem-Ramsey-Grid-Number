import json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
d=Path(sys.argv[1])
rows=json.loads((d/'rows.json').read_text());columns=sorted(set(x for _,row in rows for x in row));index={e:i for i,e in enumerate(columns)}
a=np.array([v for v,_ in rows]);x=np.repeat(np.arange(len(rows)),10);y=np.array([index[e] for _,row in rows for e in row])
M=coo_matrix((np.ones(len(x)),(y,x)),shape=(len(columns),len(rows))).tocsc()
lin=linprog(-a/1e6,A_ub=M,b_ub=np.ones(len(columns)),bounds=(0,None))
cover=np.maximum(0,np.ceil(-lin.ineqlin.marginals*1e6)).astype(np.int64)
for v,row in rows:
 deficit=v-int(sum(cover[index[e]] for e in row))
 if deficit>0:cover[index[row[0]]]+=deficit
print('cover',cover.sum(),len(np.flatnonzero(cover)))
(d/'cover.json').write_text(json.dumps([[columns[k],int(cover[k])] for k in np.flatnonzero(cover)]))
mip=milp(-a/1e6,integrality=np.ones(len(rows)),bounds=Bounds(0,1),constraints=LinearConstraint(M,-np.inf,1),options={'time_limit':12,'mip_rel_gap':1.e-8})
if mip.x is not None:
 chosen=np.flatnonzero(mip.x>0.5);sel=[rows[k][1] for k in chosen]
 assert len(set(z for g in sel for z in g))==10*len(sel)
 (d/'selected.json').write_text(json.dumps(sel))
 print('selected',len(chosen),int(a[chosen].sum()))
