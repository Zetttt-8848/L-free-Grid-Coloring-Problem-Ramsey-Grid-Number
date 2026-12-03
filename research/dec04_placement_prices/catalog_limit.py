import json,lzma,sys
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'research/r3_exact_20261202/upper/consumer'))
from transfer import square_transfer
sys.path.insert(0,str(root/'research/r3_side138_20261126'))
from verify import build_phys_geom
n=137
c=square_transfer(json.loads(lzma.decompress((root/'research/r3_side138_20261126/certificate.json.xz').read_bytes())),n)
g={m:build_phys_geom(m)[2] for m in (11,12,13)}
hypo=Counter()
for row in c['rules']:
 m=row['order']; d=row['dilation']
 if m not in g:continue
 cutoff={11:6,12:9,13:12}[m]
 assert max([z[1] for z in c['patches'] if z[0]==m])<=cutoff
 w=row['weights']
 if row['sym']:w=[w[t] for t in g[m]]
 hypo[m,d]+=2*len(row['translations_xy'])*sum(sorted(w)[:cutoff+1])
src=root/'research/r3_exact_20261202/upper/consumer'
tr=json.loads((src/'transfer137.json').read_text())
t=json.loads((src/'ten137.json').read_text());ts=dict(zip(map(tuple,t['tiers']),t['combined_t']))
gain=Counter();gain16=Counter()
for m,d,j in tr['unconditional_scores_by_order_dilation']:
 if (m,d) in hypo:
  z=hypo[m,d]-j
  assert z>=0
  gain[m]+=z;gain16[m]+=ts.get((m,d),16)*z
print(gain,gain16,sum(gain16.values()),'best possible margin',sum(gain16.values())+t['final_margin_numerator'])
