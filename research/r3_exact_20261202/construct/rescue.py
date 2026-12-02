"""Attempt a proper or single-defect repair near geometrically distant starts."""
import argparse,json,subprocess
from pathlib import Path
from run_independent import violations
from free_runs import digest,orbit
def main():
    ap=argparse.ArgumentParser();ap.add_argument('bin');ap.add_argument('radius',type=int);ap.add_argument('limit',type=int);ap.add_argument('output',type=Path)
    args=ap.parse_args();rows=[]
    for arm in json.loads(Path('free_results.json').read_text())[:3]:
        g=arm['best']['grid'];assert len(violations(g))>=2
        txt='21\n'+'\n'.join(' '.join(map(str,r)) for r in g)
        raw=subprocess.check_output([args.bin,str(args.radius),str(args.limit)],input=txt,text=True).splitlines()
        s,k=raw[0].split();record={'start':arm['start_type'],'input_sha256':digest(g),'radius':args.radius,'status':s,'nodes':int(k),'cap':args.limit}
        if s=='WITNESS':
            b=[list(map(int,line.split())) for line in raw[1:]]
            if len(b)!=21 or any(len(r)!=21 or not set(r)<=set(range(3)) for r in b): raise ValueError('board shape')
            d=sum(v!=w for a,c in zip(g,b) for v,w in zip(a,c));ds=violations(b)
            if d>args.radius or len(ds)>1:raise ValueError('invalid rescue')
            record.update(grid=b,defects=ds,distance=d,sha256=digest(b),orbit_sha256=orbit(b))
        rows.append(record);args.output.write_text(json.dumps(rows,indent=1)+'\n')
        print(record['start'],s,k,flush=True)
        if s=='WITNESS' and not ds:break
if __name__=='__main__':main()
