"""Find weighted line clique packings on the positive residual host tensor."""
import argparse, gzip, io, json
from pathlib import Path
import numpy as np
from caps import HERE, N, input_data, literal_upper, corners

def same(k):
    q,r=divmod(k,3)
    return 3*q*(q-1)//2+r*q

def pack(w):
    ii,jj=np.triu_indices(len(w),1)
    edges=np.flatnonzero(w[ii,jj]>0)
    for e in edges[np.argsort(-w[ii[edges],jj[edges]],kind='stable')]:
        a,b=ii[e],jj[e]
        price=w[a,b]
        if not price: continue
        clique=[int(a),int(b)]
        mins=np.minimum(w[a],w[b])
        best=None; score=0
        while mins.max()>0:
            z=int(mins.argmax());price=min(price,mins[z]);clique.append(z)
            benefit=int(price)*same(len(clique))
            if benefit>score:
                score=benefit;best=clique[:],int(price)
            mins=np.minimum(mins,w[z])
        if best:
            clique,price=best
            for a in clique:
                for b in clique:
                    if a!=b:w[a,b]-=price
            yield clique,price

def run(path,manifest):
    a=json.loads((HERE/'caps137.json').read_text())
    raw,domain,_=input_data(path)
    v,res=literal_upper(raw,{tuple(row[:3]):row[3] for row in a['prices']},domain)
    assert v==a['V']
    h,x,y=domain
    total=[0,0,0];used=0
    with manifest.open('wb') as f, gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as gz, io.TextIOWrapper(gz,encoding='utf-8') as out:
        for family,ids,base in [(0,y,x),(1,x+h,y),(2,x-y,x)]:
            perm=np.argsort(ids,kind='stable')
            off=0
            for line,count in zip(*np.unique(ids[perm],return_counts=True)):
                ids1=perm[off:off+count];off+=count
                i,j=base[ids1],base[ids1]+h[ids1]
                w=np.zeros((N,N),dtype=np.int64)
                w[i,j]=w[j,i]=res[ids1].clip(min=0)
                for clique,price in pack(w):
                    total[family]+=price*same(len(clique))
                    used+=1
                    out.write(json.dumps([family,int(line),clique,price],separators=(',',':'))+'\n')
    return dict(weighted_cliques=used,savings_horizontal_vertical_diagonal=total,total_saving=sum(total),
                ceiling_before=v,ceiling_after=v-sum(total),margin=a['J']-(v-sum(total)),status='FINITE-CHECKED after check_lines.py')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);a=p.parse_args()
    print(json.dumps(run(a.raw,HERE/'line_cliques.jsonl.gz'),indent=2))
