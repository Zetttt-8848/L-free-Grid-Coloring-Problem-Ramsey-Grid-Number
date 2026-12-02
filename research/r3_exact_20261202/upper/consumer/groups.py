"""Reprice five classes of lower placements with a reusable signed-residual upper inequality."""
import argparse,gzip,itertools,json,lzma,sys
from pathlib import Path
import numpy as np
from caps import HERE,UP,N,input_data,literal_upper
from transfer import square_transfer

def charge_arrays(size,offset):
    charges=np.zeros((3,size),dtype=np.int64)
    for record in gzip.open(HERE/'line_cliques.jsonl.gz','rt'):
        f,line,clique,price=json.loads(record)
        for a,b in itertools.combinations(sorted(clique),2):
            d=b-a
            x,y=[(a,line),(line-d,a),(a,a-line)][f]
            charges[f,offset[d]+(N-d)*x+y]+=price
    return charges.max(axis=0)

def group_array(cert,k,offset,reflect):
    m,d=k;L=N-1-d*(m-2)
    cells=[(j,x,y) for x in range(m-1) for y in range(x+1) for j in range(1,m-1-x)]
    bary=[(j,x-y,y,m-2-j-x) for j,x,y in cells]
    key=lambda v:(v[0],*sorted(v[1:]))
    keyids={v:i for i,v in enumerate(sorted(set(map(key,bary))))}
    lookup={v:i for i,v in enumerate(bary)}
    flip=[lookup[j,a,c,b] for j,a,b,c in bary]
    arr=np.array(cells,dtype=np.int64);h=d*arr[:,0];x=d*arr[:,1];y=d*arr[:,2]
    loc=offset[h]+x*(N-h)+y; g=np.zeros(len(reflect),dtype=np.int64);canonical=g.copy()
    for r in cert['rules']:
        if (r['order'],r['dilation'])!=k:continue
        w=np.array(r['weights'],dtype=np.int64)
        if r['sym']:w=w[[keyids[key(p)] for p in bary]]
        wr=w[flip]
        for bx,by in r['translations_xy']:
            ids=loc+bx*(N-h)+by
            canonical[ids]+=w
            g[ids]+=w
            g[loc+(L-by)*(N-h)+(L-bx)]+=wr
    assert np.array_equal(canonical+canonical[reflect],g)
    return g

def run(path,tiers=5,seed=None):
    cap=json.loads((HERE/'caps137.json').read_text())
    tr=json.loads((HERE/'transfer137.json').read_text())
    lin=json.loads((HERE/'lines137.json').read_text())
    raw,dom,_=input_data(path);h,x,y=(v.astype(np.int64) for v in dom)
    orig,res=literal_upper(raw,{tuple(e[:3]):e[3] for e in cap['prices']},dom)
    capcost=orig-int(res.clip(min=0).sum())
    offsets=np.array([0]+[sum((N-t)**2 for t in range(1,d)) for d in range(1,N)],dtype=np.int64)
    reflect=offsets[h]+(N-1-y-h)*(N-h)+(N-1-x-h)
    assert np.array_equal(reflect[reflect],np.arange(raw.size))
    z=charge_arrays(raw.size,offsets)
    j=tr['J_lower']*16;r=res*16;z*=16
    constant=16*(capcost-lin['total_saving'])
    best_j=j;best_v=constant+int(np.maximum(z,r).sum())
    assert best_v==16*lin['ceiling_after']
    cert=square_transfer(json.loads(lzma.decompress((UP/'certificate.json.xz').read_bytes())),137)
    groups=[];margins=[];independent=[]
    for m,d,J in tr['unconditional_scores_by_order_dilation'][:tiers]:
        g=group_array(cert,(m,d),offsets,reflect)
        ix=np.flatnonzero(g);groups.append(((m,d),J,ix,g[ix]))
    t=[16]*len(groups)
    if seed:
        previous=json.loads(seed.read_text())
        if previous['denominator']!=16 or previous['tiers']!=[list(g[0]) for g in groups[:len(previous['tiers'])]]:
            raise ValueError('seed tiers differ')
        for i,num in enumerate(previous['combined_t']):
            _,J,ix,g=groups[i]
            r[ix]+=(num-16)*g;j+=(num-16)*J;t[i]=num
        best_j=j;best_v=constant+int(np.maximum(z,r).sum())
        assert j-best_v==previous['final_margin_numerator']
    base_margin=best_j-best_v
    def select(rr,basej,index,old):
        key,J,ix,vals=groups[index]
        line=rr[ix];floor=z[ix];s0=int(np.maximum(floor,line).sum())
        # All terms outside this group's support cancel.
        def change(n):
            diff=n-old
            return diff*J-int(np.maximum(floor,line+diff*vals).sum())+s0
        _,num=max((change(n),n) for n in range(33))
        return num,change(num)
    for idx in range(len(groups)):
        num,gain=select(r,j,idx,t[idx]);independent.append([*groups[idx][0],num,gain])
    for indices in [range(len(groups)),reversed(range(len(groups)))]:
        for idx in indices:
            _,J,ix,vals=groups[idx];num,gain=select(r,j,idx,t[idx])
            diff=num-t[idx];r[ix]+=diff*vals;j+=diff*J;t[idx]=num
            v=constant+int(np.maximum(z,r).sum())
            assert (j-v)-(best_j-best_v)==gain
            best_j,best_v=j,v
            margins.append(j-v)
    # Independent affine reconstruction of new coefficients, with separate evaluation
    # of the four alternatives for a single rainbow/bichromatic host corner.
    rebuilt=16*res.copy();j2=16*tr['J_lower']
    for (_,J,ix,g),num in zip(groups,t):
        rebuilt[ix]+=(num-16)*g;j2+=(num-16)*J
    v2=constant+int(z.sum())+int((rebuilt-z).clip(min=0).sum())
    assert j2==best_j and v2==best_v
    return dict(denominator=16,base_margin_numerator=base_margin,tiers=[list(g[0]) for g in groups],
                independent_t_and_margin_gain_numerators=independent,combined_t=t,
                sweep_margin_numerators=margins,final_J_numerator=best_j,final_V_numerator=best_v,
                final_margin_numerator=best_j-best_v,unconditional=True,scope='explicit new fixed 137 consumer, interval 21..138')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('path',type=Path)
    parser.add_argument('--tiers',type=int,default=5)
    parser.add_argument('--start',type=Path)
    a=parser.parse_args()
    print(json.dumps(run(a.path,a.tiers,a.start),indent=2))
