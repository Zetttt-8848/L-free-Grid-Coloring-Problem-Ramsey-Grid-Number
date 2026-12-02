"""Produce checked per-line test words bounding the best independent-line saving."""
import gzip,io,json,sys
from pathlib import Path
import numpy as np
from caps import N,HERE,input_data,literal_upper
def color(w,rng):
    n=len(w)
    best=None
    for _ in range(8):
        word=rng.integers(0,3,n)
        totals=np.stack([w[:,word==c].sum(axis=1) for c in range(3)],axis=1)
        for sweep in range(32):
            changes=0
            for i in rng.permutation(n):
                old=word[i]; new=totals[i].argmin()
                if totals[i,new]<totals[i,old]:
                    changes+=1;totals[:,old]-=w[:,i];totals[:,new]+=w[:,i];word[i]=new
            if not changes:break
        score=int(totals[np.arange(n),word].sum()//2)
        if best is None or score<best[0]:best=score,word.copy()
    return best

def run(raw_file):
    cap=json.loads((HERE/'caps137.json').read_text())
    raw,domain,_=input_data(raw_file)
    v,r=literal_upper(raw,{tuple(row[:3]):row[3] for row in cap['prices']},domain)
    assert v==cap['V']
    h,x,y=domain;r=r.clip(min=0);rng=np.random.default_rng(20261202)
    totals=[0,0,0];words=0
    with (HERE/'line_words.jsonl.gz').open('wb') as bf,gzip.GzipFile(fileobj=bf,mode='wb',filename='',mtime=0) as z,io.TextIOWrapper(z,encoding='utf-8') as out:
        for family,ids,base in [(0,y,x),(1,x+h,y),(2,x-y,x)]:
            perm=np.argsort(ids,kind='stable');off=0
            for line,count in zip(*np.unique(ids[perm],return_counts=True)):
                idx=perm[off:off+count];off+=count
                i,j=base[idx],base[idx]+h[idx]
                w=np.zeros((N,N),dtype=np.int64)
                w[i,j]=w[j,i]=r[idx]
                val,word=color(w,rng)
                totals[family]+=val;words+=1
                out.write(json.dumps([family,int(line),''.join(map(str,word.tolist())),val],separators=(',',':'))+'\n')
    return dict(conditional=False,test_words=words,totals_HVD=totals,
                ceiling_on_independent_saving=sum(totals),required_strict_saving=v-cap['J']+1,
                status='local line assignments; per-line relaxation domain only')
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),indent=2))
