"""Replay the pinned physical/orbit counting code with a side-size transfer and diagnostics."""
import argparse
import hashlib
import heapq
import json
import lzma
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
UP = HERE.parents[2] / 'r3_side138_20261126'
def square_transfer(cert, side):
    shrink = 138 - side
    if shrink not in (0,1):
        raise ValueError('candidate registered only for sides 137, 138')
    cert['square_side'] = side
    for r in cert['rules']:
        limit = side - 1 - r['dilation']*(r['order']-2)
        xy = set()
        for x,y in r['translations_xy']:
            if x+y > limit:
                if x+y!=limit+1:
                    raise ValueError('unanticipated boundary displacement')
                if y>0: y-=1
                else: x-=1
            if min(x,y)>=0 and x+y<=limit:
                xy.add((x,y))
        r['translations_xy']=sorted(xy)
    cert['rules']=[r for r in cert['rules'] if r['translations_xy']]
    cert['upper_caps']=[[s,x,y,m-shrink,w] for s,x,y,m,w in cert['upper_caps']]
    if not all(s==1 for s,*_ in cert['upper_caps']):
        raise ValueError('shrinking order formula uses unit cap dilations')
    return cert

def inject(code,old,new):
    if code.count(old)!=1:
        raise ValueError('unexpected verifier source')
    return code.replace(old,new)

def run(side, dump):
    source=(UP/'verify.py').read_bytes()
    if hashlib.sha256(source).hexdigest()!='8b4c34836e1f2087612fc4ca3eb8412d1629965cb35a5c50737c3e3407c0e59c':
        raise ValueError('upstream verifier digest')
    code=source.decode()
    code=inject(code,'            J_phys += fl1 + fl2','''            group=(m,d)
            scores[group]+=fl1+fl2
            if m in (14,15):
                hypo=max(fl1, sum(sorted_w[:17])) + max(fl2, sum(sorted_w[:17]))
                added[group]+=hypo-fl1-fl2
            J_phys += fl1 + fl2''')
    code=inject(code,'    cap_phys = 0','''    if snapshot:
        dump_array(host_I,N,snapshot)
    cap_phys = 0''')
    code=inject(code,'    if margin <= 0:\n        raise ValueError(f"Non-positive contradiction margin: {margin}")','''    if N == 138 and margin != 1659966634:
        raise ValueError("positive control failed")''')
    code=inject(code,'        "status": "PASS",\n        "theorem": f"R_3(L) <= {N}",','''        "status": "FIXED_WEIGHT_DIAGNOSTIC",
        "upper_bound_terms": [cap_phys, sum(pos_wn[:u_wn]), out_phys],
        "positive_load_cutoff": (pos_wn[u_wn-1] if len(pos_wn)>=u_wn else 0),
        "largest_net_loads_h_x_y": top_loads(host_I),''')
    def top_loads(host):
        return heapq.nlargest(12,((v,h,x,y) for h,arr in host.items() for x,row in enumerate(arr) for y,v in enumerate(row)))
    def dump_array(host,n,file):
        import numpy as np
        # The single flattened tensor stores only physical Ls, step-major then x then y.
        flat=np.concatenate([np.asarray(host[h],dtype=np.int64).ravel() for h in range(1,n)])
        np.save(file,flat)
    scores,added=Counter(),Counter()
    ctx=dict(__file__=str(UP/'verify.py'),__name__='replay',scores=scores,added=added,top_loads=top_loads,
             dump_array=dump_array,snapshot=dump)
    exec(compile(code,str(UP/'verify.py'),'exec'),ctx)
    cert=square_transfer(ctx['read_json'](UP/'certificate.json.xz'),side)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'input.json'
        path.write_text(json.dumps(cert))
        res=ctx['verify_certificate'](path)
    res.pop('verify_seconds')
    res['conditional_direct_gain_by_order']={m:sum(a for (k,d),a in added.items() if k==m) for m in [14,15]}
    res['direct_gains_by_order_dilation']=[[k,d,a] for (k,d),a in added.most_common()]
    res['unconditional_scores_by_order_dilation']=[[k,d,a] for (k,d),a in scores.most_common()]
    res['physical_placements_with_multiplicity']=2*sum(len(r['translations_xy']) for r in cert['rules'])
    return res

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--side',type=int,choices=(137,138),required=True)
    p.add_argument('--dump',type=Path,help='optional temporary pre-cap int64 load tensor for follow-up')
    a=p.parse_args()
    print(json.dumps(run(a.side,a.dump),indent=2))
