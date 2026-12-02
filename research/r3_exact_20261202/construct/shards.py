"""Reproducible six-way first-difference partition with per-shard checkpoints."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from run_independent import SEED,violations
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('binary');ap.add_argument('radius',type=int);ap.add_argument('limit',type=int)
    ap.add_argument('output',type=Path);ap.add_argument('--indices',default='0,1,2,3,4,5')
    args=ap.parse_args()
    grid=json.loads(SEED.read_text())['grid']
    n=len(grid)
    digest=hashlib.sha256(SEED.read_bytes()).hexdigest()
    (defect,)=violations(grid)
    doc={'seed_sha256':digest,'radius':args.radius,'root':defect,'results':{}}
    if args.output.exists():
        doc=json.loads(args.output.read_text())
        if doc['seed_sha256']!=digest or doc['radius']!=args.radius:raise ValueError('incompatible resume')
    text=str(n)+'\n'+'\n'.join(' '.join(map(str,r)) for r in grid)
    for j in map(int,args.indices.split(',')):
        if not 0<=j<6:raise ValueError('bad shard')
        existing=doc['results'].get(str(j),{})
        if existing.get('status') in ('WITNESS','EXHAUSTED'):continue
        raw=subprocess.check_output([args.binary,str(args.radius),str(args.limit),str(j)],text=True,input=text).splitlines()
        s,k=raw[0].split(); row=dict(status=s,nodes=int(k),node_cap=args.limit)
        if s=='WITNESS':
            b=[list(map(int,line.split())) for line in raw[1:]]
            assert len(b)==n and all(len(r)==n and set(r)<=set(range(3)) for r in b)
            assert not violations(b) and sum(v!=w for a,c in zip(grid,b) for v,w in zip(a,c))<=args.radius
            row['grid']=b
        doc['results'][str(j)]=row
        doc['closed']=len(doc['results'])==6 and all(v['status']=='EXHAUSTED' for v in doc['results'].values())
        args.output.write_text(json.dumps(doc,indent=1)+'\n')
        print(j,row['status'],row['nodes'],flush=True)
if __name__=='__main__':main()
