"""Choose directly priced complements by integer gain per active T14 rule."""
import json,sys,importlib.util
from fractions import Fraction
from math import ceil
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'consumer'))
from transfer import UP,square_transfer

def rank(wide=False):
    spec=importlib.util.spec_from_file_location('pinned',UP/'verify.py')
    v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
    cert=square_transfer(v.read_json(UP/'certificate.json.xz'),137)
    corners,keys,kis,refl,perms=v.build_phys_geom(14)
    rays=v.directional_rays(14,corners)
    word="".join(json.loads((HERE.parents[2]/"boundary_certificates_20261115/triangle_literal_examples.json").read_text())["14"])
    cells={(x,y):word[x*(x-1)//2+y] for x in range(1,14) for y in range(x)}
    w0=[i for i,(h,x,y,*_) in enumerate(corners) if len({cells[x+1,y],cells[x+1+h,y],cells[x+1+h,y+h]})==3]
    assert len(w0)==17
    images=[{perm[i] for i in w0} for perm in perms]
    result=defaultdict(list)
    max_size=0;pos=0
    for index,r in enumerate(cert['rules']):
        if r['order']!=14:continue
        w=r['weights']
        if r['sym']:w=[w[i] for i in kis]
        m=2*len(r['translations_xy'])
        if not m:continue
        sw=sorted(w);orig=max(sum(sw[:15]),max(ceil(bnd*min(Fraction(a,b) for a,b in zip(w,price))) for price,bnd in rays))
        for top in sorted(set(w)):
            if not wide and top<sw[14]:continue
            S=tuple(i for i,z in enumerate(w) if z<=top)
            if len(S)==len(w):continue
            nxt=min(z for z in w if z>top)
            outside=sorted(z for z in w if z>top)
            bound=min(len(img-set(S)) for img in images)
            rhs=next((k for k in range(max(1,15-len(S)), min(15,bound,len(outside))+1) if sum(sw[:15-k])+sum(outside[:k])>orig),None)
            if rhs is None or (not wide and rhs!=1):continue
            gain=(sum(sw[:15-rhs])+sum(outside[:rhs])-orig)*m
            if gain>0:
                max_size=max(max_size,len(S));pos+=1
                result[(S,rhs)].append([index,m,orig,top,nxt,gain])
    ranked=[(sum(u[-1] for u in records),len(S),S,rhs,records) for (S,rhs),records in result.items()]
    ranked.sort(reverse=True)
    # Cap each enumeration; small cheap sets are easier. Keep the top set
    # per size threshold and document ties by literal indices.
    print('positive strata',len(ranked),'minimum size',min((c for _,c,_,_,_ in ranked),default=None))
    seen=set();output=[]
    if wide:
        ranked.sort(key=lambda x:(x[3],x[1],-x[0]))
    for cap in ([364]*5 if wide else [20,35,50,65,80]):
        for gain,c,S,rhs,records in ranked:
            if c<=cap and S not in seen:
                output.append({'joint_gain':gain,'size':c,'rhs':rhs,'support':S,'rules':records});seen.add(S);break
    print([(x['joint_gain'],x['size']) for x in output])
    return {'candidates':output,'positive_strata_count':len(ranked),
            'minimum_positive_size':min((c for _,c,_,_,_ in ranked),default=None),'highest_any_size':ranked[0][:2] if ranked else None}
if __name__=='__main__':
    for wide,path in [(False,'targets.json'),(True,'targets_wide.json')]:
        (HERE/path).write_text(json.dumps(rank(wide),indent=2)+'\n')
