"""Exact integer upper accounting on the fixed pre-cap corner weights of S137."""
import argparse, hashlib, json, lzma
from pathlib import Path
import numpy as np
from transfer import HERE, UP, square_transfer

N=137
def ceiling(m):
    return m*(m-1)//2 - (m-1)+(m-1)//3

def corners():
    blocks=[np.indices((N-h,N-h),dtype=np.int16).reshape(2,-1) for h in range(1,N)]
    X,Y=np.concatenate(blocks,axis=1)
    H=np.repeat(np.arange(1,N,dtype=np.int16),[(N-h)**2 for h in range(1,N)])
    return H,X,Y

def membership(h,x,y,bx,by,m):
    return (y>=by)&(x-y>=bx-by)&(x+h<=bx+m-2)
def orbit(bx,by,m):
    t=N-1-(m-2)
    assert bx>=0 and by>=0 and bx+by<=t
    return sorted({(bx,by),(t-by,t-bx)})
def mask(h,x,y,bx,by,m):
    starts=orbit(bx,by,m)
    result=np.zeros(x.shape,dtype=np.int8)
    for i,j in starts: result+=membership(h,x,y,i,j,m)
    return result, len(starts)*ceiling(m)
def input_data(snapshot):
    raw=np.load(snapshot)
    cert=square_transfer(json.loads(lzma.decompress((UP/'certificate.json.xz').read_bytes())),N)
    domain=corners()
    assert raw.size==domain[0].size
    caps={(bx,by,m):w for s,bx,by,m,w in cert['upper_caps']}
    return raw,domain,caps
def literal_upper(raw, caps, domain):
    # Iterate flat h grids in independent local coordinates for each cap translation.
    res=raw.copy(); cost=0
    for (bx,by,m),w in caps.items():
        for tx,ty in orbit(bx,by,m):
            cost+=w*ceiling(m)
            base=0
            for h in range(1,N):
                limit=N-h
                if h<=m-2:
                    grid=res[base:base+limit**2].reshape((limit,limit))
                    for i in range(m-1-h):
                        grid[tx+i,ty:ty+i+1]-=w
                base+=limit**2
    return int(cost+res.clip(min=0).sum()),res

def run(snapshot,n_sweep,extra):
    raw,(h,x,y),caps=input_data(snapshot)
    anchor=json.loads((HERE/'transfer137.json').read_text())
    # Convert the upper top-k triangle bound into its exact hinge representation.
    big=(0,0,N+1)
    caps[big]+=anchor['positive_load_cutoff']
    initial,init_res=literal_upper(raw,caps,(h,x,y))
    assert initial==anchor['V_upper']
    if extra:
        # At each new order start with the two maximum-offset axial placements
        # and the central translation. Include a short ladder of orders.
        for m in (135,130,125,120,114,108,101,94,87,80,72,64,56,48,40):
            limit=N+1-m
            for pair in [(0,limit),(limit,0),(0,0),(limit//2,0),(0,limit//2),(limit//2,limit-limit//2)]:
                caps.setdefault((*pair,m),0)
    res=init_res.copy(); cost=sum(len(orbit(*key))*ceiling(key[2])*w for key,w in caps.items())
    hist=[initial]
    for sweep in range(n_sweep):
        keys=list(caps)
        if sweep%2:keys.reverse()
        for key in keys:
            mult,budget=mask(h,x,y,*key)
            # Entries with multiplicity c contribute c slope units; their real
            # zero crossing is at base/c. Min is attained at a weighted upper
            # quantile of the breakpoints, rounded to one adjacent integer.
            touched=mult>0; c=mult[touched].astype(np.int64); old=caps[key]; base=res[touched]+old*c
            twice=np.concatenate([base[c==1]*2,base[c==2],base[c==2]])
            if budget>=len(twice): new=0
            else:
                k=len(twice)-1-budget
                p=max(0,int(np.partition(twice,k)[k]))
                a=p//2
                def val(w):return int(budget*w+(base-w*c.astype(np.int64)).clip(min=0).sum())
                new=a if val(a)<=val(a+1) else a+1
            if new!=old:
                res[touched]+=(old-new)*c.astype(np.int64)
                cost+=(new-old)*budget
                caps[key]=new
        score=int(cost+res.clip(min=0).sum())
        assert score<=hist[-1]
        hist.append(score)
        if hist[-1]==hist[-2]:break
    kept={k:w for k,w in caps.items() if w}
    final,res2=literal_upper(raw,kept,(h,x,y))
    assert final==hist[-1] and np.array_equal(res2,res)
    return dict(side=N,conditional=False,J=anchor['J_lower'],V=final,margin=anchor['J_lower']-final,
                sweeps=hist,price_count=len(kept),prices=[[*k,w] for k,w in kept.items()],
                residual_top_corners=[[int(res[i]),int(h[i]),int(x[i]),int(y[i])] for i in np.argsort(res,kind='stable')[-10:][::-1]],
                input_load_sha256=hashlib.sha256(raw.astype('<i8').tobytes()).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file',type=Path);p.add_argument('--sweeps',type=int,default=4)
    p.add_argument('--extra',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.file,a.sweeps,a.extra),indent=2))
