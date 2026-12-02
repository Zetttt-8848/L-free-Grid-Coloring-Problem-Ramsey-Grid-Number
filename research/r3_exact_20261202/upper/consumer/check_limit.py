"""Verify a ceiling on the independent-line minimum using explicit line words."""
import gzip,json,sys
from pathlib import Path
import numpy as np
from caps import HERE,N,input_data,literal_upper
def check(path):
    cap=json.loads((HERE/'caps137.json').read_text())
    ref=json.loads((HERE/'line_limit.json').read_text())
    raw,domain,_=input_data(path)
    v,w=literal_upper(raw,{tuple(p[:3]):p[3] for p in cap['prices']},domain)
    w=w.clip(min=0)
    colors=[{} for _ in range(3)];recorded=[{} for _ in range(3)]
    for line in gzip.open(HERE/'line_words.jsonl.gz','rt'):
        family,k,s,val=json.loads(line)
        assert len(s)==N and not set(s)-set('012') and k not in colors[family]
        colors[family][k]=np.frombuffer(s.encode(),dtype=np.uint8);recorded[family][k]=val
    accum=[{k:0 for k in bank} for bank in colors]
    off=0
    for d in range(1,N):
        n=N-d
        plane=w[off:off+n*n].reshape((n,n));off+=n*n
        for y in range(n):
            row=colors[0][y];accum[0][y]+=int(plane[:,y][row[:n]==row[d:]].sum())
        for x in range(n):
            col=colors[1][x+d];accum[1][x+d]+=int(plane[x,:][col[:n]==col[d:]].sum())
        for gap in range(1-n,n):
            x=np.arange(max(0,gap),min(n,n+gap))
            diag=colors[2][gap]
            accum[2][gap]+=int(plane[x,x-gap][diag[x]==diag[x+d]].sum())
    assert recorded==accum
    totals=[sum(entry.values()) for entry in accum]
    assert ref['totals_HVD']==totals
    deficit=v-cap['J'];maxsave=sum(totals)
    return {'status':'PASS','guaranteed_remaining_deficit_at_fixed_prices':deficit-maxsave,'max_possible_independent_saving_at_most':maxsave,'side':N}
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1])),indent=2))
